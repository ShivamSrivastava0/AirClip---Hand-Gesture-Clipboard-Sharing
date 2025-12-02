# network/client.py
import socket
import struct
import json

LEN_FMT = "!Q"

def send_payload(host, port, payload_dict, timeout=3.0):
    raw = json.dumps(payload_dict).encode('utf-8')
    packed_len = struct.pack(LEN_FMT, len(raw))
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(timeout)
    try:
        s.connect((host, port))
        s.sendall(packed_len + raw)
        return True
    except Exception as e:
        print("[client] send failed:", e)
        return False
    finally:
        s.close()

def discover_receivers(broadcast_port=37020, listen_timeout=1.0, probe_msg="AIRCLIP_DISCOVER"):
    import socket, time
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
                    port = int(text.split(":",1)[1])
                    results.append((addr[0], port))
            except socket.timeout:
                break
            if time.time() - start > listen_timeout:
                break
        return results
    finally:
        sock.close()

def discover_responder(listen_port=37020, respond_port=5001, stop_event=None):
    import socket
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
