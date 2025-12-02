# network/server.py
import socket
import struct
import json
import threading

LEN_FMT = "!Q"

def recv_all(conn, n):
    data = b''
    while len(data) < n:
        packet = conn.recv(n - len(data))
        if not packet:
            return None
        data += packet
    return data

def start_tcp_server(host="0.0.0.0", port=5001, on_payload=None, stop_event=None):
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
            threading.Thread(target=_handle_conn, args=(conn, addr, on_payload), daemon=True).start()
    finally:
        s.close()

def _handle_conn(conn, addr, on_payload):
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
            print("Server failed to decode payload:", e)
