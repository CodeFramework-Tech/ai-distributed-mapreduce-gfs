import socket
import json
import os
import subprocess

def run_master():
    # Load your config
    with open('config.json', 'r') as f:
        config = json.load(f)
    
    # This uses FFmpeg to split your video
    print("Master splitting video...")
    subprocess.run(['ffmpeg', '-i', 'traffic_video.mp4', '-c', 'copy', '-map', '0', 
                    '-segment_time', '10', '-f', 'segment', 'chunk%03d.mp4'])
    
    chunks = [f for f in os.listdir('.') if f.startswith('chunk')]
    workers = config['workers']
    
    # Scenario 1: Round-Robin Logic
    for i, chunk in enumerate(chunks):
        worker = workers[i % len(workers)] 
        print(f"Sending {chunk} to {worker['name']} at {worker['ip']}")
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        try:
            s.connect((worker['ip'], worker['port']))
            s.send(chunk.encode())
            with open(chunk, 'rb') as f:
                s.sendall(f.read())
            s.close()
        except:
            print(f"Worker {worker['name']} is offline!")

if __name__ == "__main__":
    run_master()
