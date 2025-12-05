#!/usr/bin/env python3
"""
AirClip - Hand Gesture Clipboard Sharing (Consolidated Version)
Single file implementation with all features integrated.
Send/receive text and images between devices using hand gestures.
"""

import cv2
import mediapipe as mp
import pyperclip
import socket
import struct
import json
import threading
import time
import os
import argparse
import base64
import numpy as np
import re

# ============================================================
# CONFIGURATION
# ============================================================
TCP_PORT = 5001
UDP_DISCOVERY_PORT = 37020
LEN_FMT = "!Q"

# ============================================================
# HAND TRACKING & GESTURE DETECTION
# ============================================================

class HandTracker:
    """MediaPipe hand detection wrapper"""
    def __init__(self, max_num_hands=1, min_detection_confidence=0.7, min_tracking_confidence=0.7):
        mp_hands = mp.solutions.hands
        self.hands = mp_hands.Hands(
            max_num_hands=max_num_hands,
            min_detection_confidence=min_detection_confidence,
            min_tracking_confidence=min_tracking_confidence
        )
        self.drawing = mp.solutions.drawing_utils
        self.mp_hands = mp_hands

    def process(self, frame_bgr):
        """Process frame and return hand detection results"""
        rgb = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)
        return self.hands.process(rgb)

    def draw(self, frame, hand_landmarks):
        """Draw hand landmarks on frame"""
        self.drawing.draw_landmarks(frame, hand_landmarks, self.mp_hands.HAND_CONNECTIONS)


def count_fingers(landmarks):
    """
    Count extended fingers from hand landmarks.
    Returns: 0-5 (number of extended fingers)
    """
    if not landmarks or len(landmarks) < 21:
        return 0
    
    cnt = 0
    thresh = (landmarks[0].y * 100 - landmarks[9].y * 100) / 2
    
    # Index finger
    if (landmarks[5].y * 100 - landmarks[8].y * 100) > thresh:
        cnt += 1
    # Middle finger
    if (landmarks[9].y * 100 - landmarks[12].y * 100) > thresh:
        cnt += 1
    # Ring finger
    if (landmarks[13].y * 100 - landmarks[16].y * 100) > thresh:
        cnt += 1
    # Pinky finger
    if (landmarks[17].y * 100 - landmarks[20].y * 100) > thresh:
        cnt += 1
    # Thumb
    if (landmarks[5].x * 100 - landmarks[4].x * 100) > 6:
        cnt += 1
    
    return cnt


def classify_gesture(landmarks):
    """
    Classify gesture based on finger count.
    - 0 fingers (fist) = COPY
    - 5 fingers (open palm) = PASTE
    """
    if not landmarks or len(landmarks) < 21:
        return None
    
    finger_count = count_fingers(landmarks)
    
    if finger_count == 0:
        return "copy"
    elif finger_count == 5:
        return "paste"
    return None


# ============================================================
# CLIPBOARD UTILITIES
# ============================================================

def copy_text(text):
    """Copy text to clipboard"""
    try:
        pyperclip.copy(text)
        return True
    except Exception as e:
        print(f"[clipboard] Copy failed: {e}")
        return False


def get_clipboard_text():
    """Get text from clipboard"""
    try:
        return pyperclip.paste()
    except Exception as e:
        print(f"[clipboard] Paste failed: {e}")
        return ""


def extract_main_content(text):
    """
    Extract main content from text, removing UI elements.
    Cleans up clipboard data from IDE/terminals.
    """
    if not text or not text.strip():
        return ""
    
    lines = text.split('\n')
    cleaned_lines = []
    
    for line in lines:
        line = line.strip()
        if not line:
            continue
        
        # Skip file paths
        if re.match(r'^[A-Z]:\\|^/[a-zA-Z]', line):
            continue
        
        # Skip timestamps
        if re.match(r'^\d{1,2}[:/]\d{1,2}[:/]\d{2,4}', line):
            continue
        
        # Skip terminal prompts
        if re.match(r'^[>$#]\s*', line):
            continue
        
        # Skip IDE UI elements
        if any(skip in line.lower() for skip in [
            'terminal', 'output', 'problems', 'debug console',
            'file explorer', 'solution explorer', 'navigator'
        ]):
            continue
        
        cleaned_lines.append(line)
    
    return '\n'.join(cleaned_lines)


# ============================================================
# IMAGE UTILITIES
# ============================================================

def encode_image_to_base64(img_bgr, ext=".jpg", jpeg_quality=85):
    """Encode OpenCV BGR image to base64 JPEG string"""
    encode_param = [int(cv2.IMWRITE_JPEG_QUALITY), jpeg_quality]
    success, buff = cv2.imencode(ext, img_bgr, encode_param)
    if not success:
        raise RuntimeError("Image encoding failed")
    return base64.b64encode(buff.tobytes()).decode('utf-8')


def decode_image_from_base64(b64str):
    """Decode base64 JPEG to OpenCV BGR image"""
    b = base64.b64decode(b64str.encode('utf-8'))
    arr = np.frombuffer(b, dtype=np.uint8)
    return cv2.imdecode(arr, cv2.IMREAD_COLOR)


def save_image_and_open_temp(img, fname):
    """Save image to file"""
    try:
        cv2.imwrite(fname, img)
        print(f"[image] Saved to {fname}")
        return True
    except Exception as e:
        print(f"[image] Save failed: {e}")
        return False


# ============================================================
# NETWORK - TCP CLIENT
# ============================================================

def send_payload(host, port, payload_dict, timeout=3.0):
    """Send JSON payload to receiver via TCP"""
    raw = json.dumps(payload_dict).encode('utf-8')
    packed_len = struct.pack(LEN_FMT, len(raw))
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(timeout)
    try:
        s.connect((host, port))
        s.sendall(packed_len + raw)
        return True
    except Exception as e:
        print(f"[network] Send failed: {e}")
        return False
    finally:
        s.close()


def discover_receivers(broadcast_port=37020, listen_timeout=1.0, probe_msg="AIRCLIP_DISCOVER"):
    """
    Discover receivers on LAN via UDP broadcast.
    Returns list of (ip, port) tuples
    """
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM, socket.IPPROTO_UDP)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
    sock.settimeout(listen_timeout)
    try:
        sock.sendto(probe_msg.encode('utf-8'), ('<broadcast>', broadcast_port))
        start = time.time()
        results = []
        while True:
            try:
                data, addr = sock.recvfrom(1024)
                text = data.decode('utf-8')
                if text.startswith("AIRCLIP_HERE:"):
                    port = int(text.split(":", 1)[1])
                    results.append((addr[0], port))
            except socket.timeout:
                break
            if time.time() - start > listen_timeout:
                break
        return results
    finally:
        sock.close()


# ============================================================
# NETWORK - TCP SERVER
# ============================================================

def recv_all(conn, n):
    """Receive exactly n bytes from socket"""
    data = b''
    while len(data) < n:
        packet = conn.recv(n - len(data))
        if not packet:
            return None
        data += packet
    return data


def _handle_tcp_connection(conn, addr, on_payload):
    """Handle single TCP connection"""
    with conn:
        len_bytes = recv_all(conn, struct.calcsize(LEN_FMT))
        if not len_bytes:
            return
        payload_len = struct.unpack(LEN_FMT, len_bytes)[0]
        body = recv_all(conn, payload_len)
        if not body:
            return
        try:
            payload = json.loads(body.decode('utf-8'))
            if on_payload:
                on_payload(payload, addr)
        except Exception as e:
            print(f"[server] Decode failed: {e}")


def start_tcp_server(host="0.0.0.0", port=5001, on_payload=None, stop_event=None):
    """Start TCP server to receive payloads"""
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    s.bind((host, port))
    s.listen(5)
    print(f"[server] Listening on {host}:{port}")
    try:
        while stop_event is None or not stop_event.is_set():
            s.settimeout(1.0)
            try:
                conn, addr = s.accept()
            except socket.timeout:
                continue
            threading.Thread(
                target=_handle_tcp_connection, 
                args=(conn, addr, on_payload), 
                daemon=True
            ).start()
    finally:
        s.close()


def discover_responder(listen_port=37020, respond_port=5001, stop_event=None):
    """Listen for discovery requests and respond with TCP port"""
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.bind(('', listen_port))
    s.settimeout(1.0)
    try:
        while stop_event is None or not stop_event.is_set():
            try:
                data, addr = s.recvfrom(1024)
            except socket.timeout:
                continue
            if data.decode('utf-8') == "AIRCLIP_DISCOVER":
                resp = f"AIRCLIP_HERE:{respond_port}".encode('utf-8')
                s.sendto(resp, addr)
    finally:
        s.close()


# ============================================================
# MAIN APPLICATION
# ============================================================

def main(role, target_ip=None, web_port=5002):
    """Main AirClip loop"""
    print(f"[airclip] Starting as {role.upper()}")
    
    # Initialize hand tracking
    tracker = HandTracker()
    
    # Open camera
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("[ERROR] Cannot open camera")
        return
    
    # Create directories
    os.makedirs("received/images", exist_ok=True)
    os.makedirs("received/text", exist_ok=True)
    
    # State variables
    stop_event = threading.Event()
    payload_queue = []
    buffered_payload = None
    prev_gesture = None
    start_init = False
    start_time = 0
    action_text = ""
    last_action_time = 0
    
    # Start server if receiver
    if role == "receiver":
        def on_payload_received(payload, addr):
            nonlocal buffered_payload
            print(f"[receiver] Got {payload.get('type')} from {addr}")
            buffered_payload = payload
        
        server_thread = threading.Thread(
            target=start_tcp_server,
            kwargs=dict(host="0.0.0.0", port=TCP_PORT, on_payload=on_payload_received, stop_event=stop_event),
            daemon=True
        )
        server_thread.start()
        
        discovery_thread = threading.Thread(
            target=discover_responder,
            kwargs=dict(listen_port=UDP_DISCOVERY_PORT, respond_port=TCP_PORT, stop_event=stop_event),
            daemon=True
        )
        discovery_thread.start()
        
        print(f"[receiver] Server listening on port {TCP_PORT}")
        print(f"[receiver] Discovery on UDP port {UDP_DISCOVERY_PORT}")
    
    # Discover receiver if sender
    if role == "sender" and target_ip is None:
        print("[sender] Discovering receivers...")
        found = discover_receivers(broadcast_port=UDP_DISCOVERY_PORT, listen_timeout=2.0)
        if found:
            target_ip = found[0][0]
            print(f"[sender] Found receiver at {target_ip}")
        else:
            print("[sender] No receivers found. Use --target to specify IP.")
    
    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            frame = cv2.flip(frame, 1)
            h, w, c = frame.shape
            
            # Hand tracking
            results = tracker.process(frame)
            gesture = None
            
            if results.multi_hand_landmarks:
                hand_keypoints = results.multi_hand_landmarks[0]
                tracker.draw(frame, hand_keypoints)
                gesture = classify_gesture(hand_keypoints.landmark)
                
                # Debounce gesture (300ms threshold)
                end_time = time.time()
                if prev_gesture != gesture:
                    if not start_init:
                        start_time = time.time()
                        start_init = True
                    elif (end_time - start_time) > 0.3:
                        prev_gesture = gesture
                        start_init = False
                        
                        # SENDER: Copy gesture (fist)
                        if role == "sender" and gesture == "copy":
                            now = time.time()
                            if now - last_action_time > 2.0:
                                last_action_time = now
                                try:
                                    clipboard_text = get_clipboard_text().strip()
                                    
                                    if clipboard_text:
                                        # Send clipboard text
                                        cleaned = extract_main_content(clipboard_text)
                                        if cleaned:
                                            payload = {"type": "text", "data": cleaned}
                                            if send_payload(target_ip, TCP_PORT, payload):
                                                action_text = f"✓ Sent text ({len(cleaned)} chars)"
                                                print(f"[sender] Sent text to {target_ip}")
                                            else:
                                                action_text = "✗ Send failed"
                                        else:
                                            action_text = "Empty clipboard"
                                    else:
                                        # Send camera frame
                                        b64 = encode_image_to_base64(frame)
                                        payload = {"type": "image", "data": b64}
                                        if send_payload(target_ip, TCP_PORT, payload):
                                            action_text = "✓ Sent image"
                                            print(f"[sender] Sent image to {target_ip}")
                                        else:
                                            action_text = "✗ Send failed"
                                except Exception as e:
                                    print(f"[sender] Error: {e}")
                                    action_text = "Error"
                        
                        # RECEIVER: Paste gesture (open palm)
                        elif role == "receiver" and gesture == "paste" and buffered_payload:
                            now = time.time()
                            if now - last_action_time > 2.0:
                                last_action_time = now
                                payload_type = buffered_payload.get("type")
                                
                                if payload_type == "text":
                                    text_data = buffered_payload.get("data", "")
                                    try:
                                        copy_text(text_data)
                                        fname = os.path.join("received/text", f"pasted_{int(time.time())}.txt")
                                        with open(fname, "w", encoding="utf-8") as f:
                                            f.write(text_data)
                                        print(f"[receiver] ✓ Pasted text to clipboard")
                                        action_text = "✓ Pasted text!"
                                    except Exception as e:
                                        print(f"[receiver] Paste error: {e}")
                                        action_text = "✗ Paste failed"
                                
                                elif payload_type == "image":
                                    b64 = buffered_payload.get("data")
                                    try:
                                        img = decode_image_from_base64(b64)
                                        fname = os.path.join("received/images", f"pasted_{int(time.time())}.jpg")
                                        save_image_and_open_temp(img, fname)
                                        print(f"[receiver] ✓ Pasted image")
                                        action_text = "✓ Pasted image!"
                                    except Exception as e:
                                        print(f"[receiver] Image error: {e}")
                                        action_text = "✗ Paste failed"
                                
                                buffered_payload = None
            else:
                if action_text and (time.time() - last_action_time) > 1.5:
                    action_text = ""
                prev_gesture = None
                start_init = False
            
            # Display info
            status = f"{role.upper()}"
            if role == "sender":
                status += f" -> {target_ip or 'searching...'}"
            cv2.putText(frame, status, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (220, 220, 220), 2)
            
            if gesture:
                cv2.putText(frame, f"Gesture: {gesture.upper()}", (10, 70), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
            
            if action_text:
                color = (0, 255, 0) if "✓" in action_text else (0, 0, 255)
                cv2.putText(frame, action_text, (10, 110), cv2.FONT_HERSHEY_SIMPLEX, 1, color, 3)
            
            if role == "receiver" and buffered_payload:
                cv2.putText(frame, "Content ready! Show OPEN PALM to paste", (10, 150), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            
            cv2.imshow("AirClip (Q to quit)", frame)
            
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
    
    finally:
        stop_event.set()
        cap.release()
        cv2.destroyAllWindows()
        print("[airclip] Shutdown complete")


# ============================================================
# ENTRY POINT
# ============================================================

if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="AirClip - Hand Gesture Clipboard Sharing",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Start receiver
  python main.py receiver
  
  # Start sender with auto-discovery
  python main.py sender
  
  # Start sender targeting specific IP
  python main.py sender --target 192.168.1.100
        """
    )
    parser.add_argument("role", choices=["sender", "receiver"], help="Run as sender or receiver")
    parser.add_argument("--target", type=str, default=None, help="Target receiver IP (sender only)")
    parser.add_argument("--web-port", type=int, default=5002, help="Web UI port (if enabled)")
    
    args = parser.parse_args()
    main(args.role, target_ip=args.target, web_port=args.web_port)
