"""TCP client: connects to the server IP on port 9000, sends a message, prints the reply.

Examples:
  python -m sockets.client 127.0.0.1
  python -m sockets.client 192.168.1.5 --message "hello from B" --hold 15
--hold keeps the connection open after the reply so you can run `ss -tnp`.
"""
import argparse
import socket
import sys
import time

PORT = 9000


def main():
    parser = argparse.ArgumentParser(description="TCP client for the LOCAL/REMOTE server")
    parser.add_argument("host", help="server IP to connect to")
    parser.add_argument("--port", type=int, default=PORT)
    parser.add_argument("--message", default="hello")
    parser.add_argument("--hold", type=float, default=10, help="seconds to keep the connection open")
    args = parser.parse_args()

    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(5)
    try:
        sock.connect((args.host, args.port))
    except ConnectionRefusedError:
        print(f"Connection refused by {args.host}:{args.port}")
        sys.exit(1)
    except OSError as exc:
        print(f"Could not connect to {args.host}:{args.port}: {exc}")
        sys.exit(1)

    with sock:
        local_ip, local_port = sock.getsockname()
        print(f"Connected: {local_ip}:{local_port} -> {args.host}:{args.port}")
        sock.sendall(args.message.encode())
        print("Server replied:", sock.recv(1024).decode())
        if args.hold > 0:
            print(f"Holding connection open for {args.hold:g}s (run ss -tnp now)")
            time.sleep(args.hold)
    print("Connection closed")


if __name__ == "__main__":
    main()
