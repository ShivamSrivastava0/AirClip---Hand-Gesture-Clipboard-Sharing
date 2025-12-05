# sender_receiver.py
import os
import cv2
import time
import threading
import queue
import argparse
import atexit

from gestures.hand_tracking import HandTracker
from gestures.gesture_utils import classify_gesture
from network.server import start_tcp_server
from network.client import send_payload, discover_receivers, discover_responder
from utils.clipboard import copy_text, get_clipboard_text, save_image_and_open_temp, image_to_clipboard
from utils.image_utils import encode_image_to_base64_bgr, decode_image_from_base64_bgr
import web_app

TCP_PORT = 5001
UDP_DISCOVERY_PORT = 37020

payload_queue = queue.Queue()
stop_event = threading.Event()
last_saved_image_path = None

def on_payload_received(payload, addr):
    print(f"[network] Received payload from {addr}: type={payload.get('type')}")
    payload_queue.put(payload)

def start_server_thread():
    t = threading.Thread(target=start_tcp_server, kwargs=dict(host="0.0.0.0", port=TCP_PORT, on_payload=on_payload_received, stop_event=stop_event), daemon=True)
    t.start()
    return t

def start_discovery_responder_thread():
    t = threading.Thread(target=discover_responder, kwargs=dict(listen_port=UDP_DISCOVERY_PORT, respond_port=TCP_PORT, stop_event=stop_event), daemon=True)
    t.start()
    return t

def start_web_thread(host="0.0.0.0", port=5002):
    t = threading.Thread(target=web_app.run_web, kwargs=dict(host=host, port=port), daemon=True)
    t.start()
    return t

def main(role, target_ip=None, web_port=5002):
    global last_saved_image_path
    print("[airclip] Starting as:", role)
    tracker = HandTracker()
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("ERROR: Cannot open camera")
        return

    # ensure folders
    os.makedirs("received/images", exist_ok=True)
    os.makedirs("received/text", exist_ok=True)

    server_thread = None
    discovery_thread = None
    web_thread = None

    if role == "receiver":
        server_thread = start_server_thread()
        discovery_thread = start_discovery_responder_thread()
        web_thread = start_web_thread(port=web_port)
        print("[receiver] server + discovery + web UI started.")

    if role == "sender" and target_ip is None:
        print("[sender] Searching for receivers on LAN...")
        found = discover_receivers(broadcast_port=UDP_DISCOVERY_PORT, listen_timeout=1.0)
        if found:
            target_ip = found[0][0]
            print("[sender] Using discovered receiver:", target_ip)
        else:
            print("[sender] No receivers discovered. Use --target to specify IP.")

    last_gesture = None
    last_copy_time = 0
    last_paste_time = 0
    buffered_payload = None

    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            frame = cv2.flip(frame, 1)
            h, w = frame.shape[:2]
            results = tracker.process(frame)
            gesture = None
            if results.multi_hand_landmarks:
                for hand in results.multi_hand_landmarks:
                    tracker.draw(frame, hand)
                    gesture = classify_gesture(hand.landmark)
                    break

            # SENDER side: when copy gesture, capture text or image and send
            if role == "sender" and gesture == "copy":
                now = time.time()
                if now - last_copy_time > 1.0:
                    last_copy_time = now
                    txt = get_clipboard_text().strip()
                    if txt:
                        payload = {"type": "text", "data": txt}
                        ok = False
                        if target_ip:
                            ok = send_payload(target_ip, TCP_PORT, payload)
                        if ok:
                            print("[sender] Sent text to", target_ip)
                        else:
                            print("[sender] Failed to send (no target or network error)")
                    else:
                        # send camera frame
                        b64 = encode_image_to_base64_bgr(frame)
                        payload = {"type": "image", "data": b64}
                        ok = False
                        if target_ip:
                            ok = send_payload(target_ip, TCP_PORT, payload)
                        if ok:
                            print("[sender] Sent image frame to", target_ip)
                        else:
                            print("[sender] Failed to send (no target or network error)")

            # RECEIVER: check queue for incoming payloads (non-blocking)
            if role == "receiver":
                try:
                    if buffered_payload is None:
                        buffered_payload = payload_queue.get_nowait()
                        print("[receiver] buffered new payload:", buffered_payload.get("type"))
                        # also notify web UI there's buffered content (optional)
                except Exception:
                    pass

                # show small overlay while payload buffered (visual cue)
                if buffered_payload is not None:
                    cv2.putText(frame, "Buffered: " + buffered_payload.get("type", ""), (10,70), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (20,200,20), 2)

                # on paste gesture, accept buffered payload
                if buffered_payload and gesture == "paste":
                    now = time.time()
                    if now - last_paste_time > 0.8:
                        last_paste_time = now
                        if buffered_payload.get("type") == "text":
                            txt = buffered_payload.get("data", "")
                            copy_text(txt)
                            fname = os.path.join("received", "text", f"pasted_{int(time.time())}.txt")
                            with open(fname, "w", encoding="utf-8") as f:
                                f.write(txt)
                            print("[receiver] Pasted text saved to", fname)
                            # notify web UI
                            web_app.socketio.emit('pasted_text', {"text": txt, "path": fname})
                        elif buffered_payload.get("type") == "image":
                            b64 = buffered_payload.get("data")
                            img = decode_image_from_base64_bgr(b64)
                            fname = os.path.join("received", "images", f"pasted_{int(time.time())}.jpg")
                            cv2.imwrite(fname, img)
                            last_saved_image_path = fname
                            print("[receiver] Pasted image saved to", fname)
                            # try to put into OS clipboard, fallback to opening image
                            success_clip = image_to_clipboard(img)
                            if not success_clip:
                                save_image_and_open_temp(img, fname)
                            # notify web UI (image data sent back to browser as base64 too)
                            web_app.socketio.emit('pasted_image', {"data": b64, "path": fname})
                        buffered_payload = None

            # overlays & status
            status = f"Role: {role.upper()}"
            if role == "sender":
                status += f" -> {target_ip or 'no-target'}"
            else:
                status += f" (listening:{TCP_PORT})"
            cv2.putText(frame, status, (10,30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (220,220,220), 2)
            gesture_txt = f"Gesture: {gesture or '-'}"
            cv2.putText(frame, gesture_txt, (10, 100), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (180,180,180), 2)

            cv2.imshow("AirClip - Press Q or Esc to quit", frame)
            key = cv2.waitKey(1) & 0xFF
            if key == 27 or key == ord('q'):
                break

    finally:
        stop_event.set()
        cap.release()
        cv2.destroyAllWindows()
        print("[airclip] shutting down.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="AirClip: Hand Gesture Clipboard Sharing")
    parser.add_argument("role", choices=["sender", "receiver"], help="Run as sender or receiver")
    parser.add_argument("--target", type=str, default=None, help="Target receiver IP (sender only)")
    parser.add_argument("--web-port", type=int, default=5002, help="Web UI port (receiver only)")
    args = parser.parse_args()
    
    main(args.role, target_ip=args.target, web_port=args.web_port)
