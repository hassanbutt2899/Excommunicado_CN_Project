"""TCP server on port 9000. Prints each client's IP:port and replies LOCAL or REMOTE.

LOCAL  = client IP is loopback (127.x) or this server's own LAN IP (SERVER_IP).
REMOTE = any other IP.

Examples:
  python -m sockets.server --host 127.0.0.1                      (tests 1 and 2)
  python -m sockets.server --host 0.0.0.0 --server-ip 192.168.1.5 (tests 3 and 4)
"""
import argparse
import ipaddress
import os
import socket
import threading

try:                                   # optional: lets SERVER_IP come from .env
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

PORT = 9000


def classify(client_ip, server_ip):
    try:
        if ipaddress.ip_address(client_ip).is_loopback:
            return "LOCAL"
    except ValueError:
        pass
    return "LOCAL" if client_ip == server_ip else "REMOTE"


def handle(conn, addr, server_ip):
    client_ip, client_port = addr[0], addr[1]
    label = classify(client_ip, server_ip)
    print(f"Client connected: {client_ip}:{client_port} -> {label}", flush=True)
    with conn:
        try:
            message = conn.recv(1024)
            print(f"Message from {client_ip}:{client_port}: {message.decode(errors='replace')!r}", flush=True)
            conn.sendall(label.encode())
            while conn.recv(1024):     # keep the connection open until the client closes it (for ss -tnp)
                pass
        except OSError:
            pass
    print(f"Client closed: {client_ip}:{client_port}", flush=True)


def serve(host, port, server_ip, ready=None):
    listener = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    listener.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    listener.bind((host, port))
    listener.listen()
    print(f"Listening on {host}:{port} (server IP {server_ip})", flush=True)
    if ready:
        ready.set()
    with listener:
        while True:
            conn, addr = listener.accept()
            threading.Thread(target=handle, args=(conn, addr, server_ip), daemon=True).start()


def main():
    parser = argparse.ArgumentParser(description="LOCAL/REMOTE TCP server")
    parser.add_argument("--host", default="127.0.0.1", help="bind address: 127.0.0.1 or 0.0.0.0")
    parser.add_argument("--port", type=int, default=PORT)
    parser.add_argument("--server-ip", default=os.getenv("SERVER_IP", "127.0.0.1"),
                        help="this machine's LAN IP (default: SERVER_IP from .env)")
    args = parser.parse_args()
    try:
        serve(args.host, args.port, args.server_ip)
    except KeyboardInterrupt:
        print("\nServer stopped")


if __name__ == "__main__":
    main()
