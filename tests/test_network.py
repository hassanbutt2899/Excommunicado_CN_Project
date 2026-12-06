import socket
import threading
from sockets.server import classify, handle

def test_classification():
    assert classify('127.0.0.1','192.168.1.5') == 'LOCAL'
    assert classify('192.168.1.5','192.168.1.5') == 'LOCAL'
    assert classify('192.168.1.6','192.168.1.5') == 'REMOTE'

def test_socket_exchange():
    with socket.socket() as listener:
        listener.bind(('127.0.0.1',0)); listener.listen()
        def server():
            conn, addr = listener.accept()
            handle(conn,addr,'127.0.0.1')
        worker=threading.Thread(target=server,daemon=True); worker.start()
        with socket.create_connection(listener.getsockname(),timeout=3) as client:
            client.sendall(b'hello'); assert client.recv(1024)==b'LOCAL'
        worker.join(3); assert not worker.is_alive()
