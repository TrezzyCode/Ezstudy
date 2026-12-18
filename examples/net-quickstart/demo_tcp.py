"""Minimal TCP client/server on localhost: connect (three-way handshake), send, close
(four-way teardown). Runs entirely on 127.0.0.1; nothing leaves the machine.

    python demo_tcp.py
"""
import socket
import threading

ready = threading.Event()


def server(port_box):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as srv:
        # Lets the server restart at once even if an old connection on this port is
        # still in TIME_WAIT (otherwise: "Address already in use").
        srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        srv.bind(("127.0.0.1", 0))
        srv.listen(1)
        port_box.append(srv.getsockname()[1])
        ready.set()
        conn, addr = srv.accept()          # returns after the handshake completes
        with conn:
            data = b""
            while chunk := conn.recv(1024):  # recv() returns b"" once the client sent FIN
                data += chunk
            print(f"server: got {len(data)} bytes, client closed its side")
            conn.sendall(b"bye")


port_box = []
t = threading.Thread(target=server, args=(port_box,))
t.start()
ready.wait()
with socket.create_connection(("127.0.0.1", port_box[0])) as cli:   # SYN / SYN+ACK / ACK
    print("client: connected")
    cli.sendall(b"x" * 5000)
    cli.shutdown(socket.SHUT_WR)          # send FIN: "I have nothing more to send"
    print("client: reply =", cli.recv(1024).decode())
t.join()
print("done: the client closed first, so it is the side that waits in TIME_WAIT")
