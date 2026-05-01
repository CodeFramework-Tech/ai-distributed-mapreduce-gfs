import socket
import json

def run_worker(port=5001):
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.bind(('0.0.0.0', port))
    server.listen(5)
    print(f"Worker Node is active and listening on port {port}...")

    while True:
        client, addr = server.accept()
        data = client.recv(1024).decode()
        if data:
            task = json.loads(data)
            print(f"Processing chunk: {task['chunk']}")
            
            # Simulated Map Phase: Finding "Events" in traffic video
            result = {
                "chunk": task['chunk'],
                "events_found": ["Speeding Car", "Traffic Jam"],
                "status": "Completed"
            }
            client.send(json.dumps(result).encode())
        client.close()

if __name__ == "__main__":
    run_worker()