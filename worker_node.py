import socket
import sys

def start_worker(port):
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.bind(('0.0.0.0', port))
    s.listen(5)
    print(f"Worker waiting for video chunks on port {port}...")

    while True:
        conn, addr = s.accept()
        data = conn.recv(1024)
        if data:
            print(f"Received chunk data from {addr}")
            conn.sendall(b"ACK") # Tell master we got it
        conn.close()

if __name__ == "__main__":
    port_to_use = int(sys.argv[1]) if len(sys.argv) > 1 else 5001
    start_worker(port_to_use)
