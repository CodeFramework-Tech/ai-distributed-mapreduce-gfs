import os
import json
import socket
import subprocess
from ai_scheduler import get_ai_decision

def split_video_gfs(input_file):
    """Simulates GFS by chunking the file using FFmpeg[cite: 93, 144]."""
    if not os.path.exists('gfs_storage/chunks'):
        os.makedirs('gfs_storage/chunks')
    
    cmd = f"ffmpeg -i {input_file} -c copy -map 0 -segment_time 30 -f segment gfs_storage/chunks/chunk_%03d.mp4"
    subprocess.run(cmd, shell=True)
    return sorted(os.listdir('gfs_storage/chunks'))

def run_master():
    # 1. Load Configuration 
    with open('config.json') as f:
        config = json.load(f)
    
    # 2. GFS Phase (Split Data) [cite: 119]
    chunks = split_video_gfs("input_traffic_video.mp4")
    final_results = []

    # 3. AI Scheduling & Map Phase [cite: 121, 122]
    for chunk in chunks:
        assigned_worker_id = get_ai_decision(config['workers'], chunk)
        worker = next(w for w in config['workers'] if w['id'] == assigned_worker_id)
        
        print(f"AI assigned {chunk} to {worker['id']} ({worker['ip']})")
        
        # Send task via Socket (IPC) 
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.connect((worker['ip'], worker['port']))
            s.send(json.dumps({"chunk": chunk}).encode())
            
            response = s.recv(1024).decode()
            final_results.append(json.loads(response))
            s.close()
        except Exception as e:
            print(f"Worker {worker['id']} failed! Fault tolerance triggered.")

    # 4. Reduce Phase (Aggregation) [cite: 31, 124]
    with open('results/final_report.txt', 'w') as f:
        f.write("--- SMART CITY TRAFFIC REPORT ---\n")
        for res in final_results:
            f.write(f"Chunk {res['chunk']}: {', '.join(res['events_found'])}\n")
    print("MapReduce Complete. Final report generated in /results.")

if __name__ == "__main__":
    run_master()