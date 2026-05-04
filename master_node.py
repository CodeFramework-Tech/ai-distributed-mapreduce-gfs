import socket
import threading
import os
import math
import time
from google import genai


# --- 1. CONFIGURATION ---
client = genai.Client(api_key="AIzaSyAHxMRWuyilyjos1q5XUctS8RZviZwXeRQ")
MODEL_NAME = "gemini-1.5-flash"

# --- 3. AI SCHEDULER LOGIC ---
def get_ai_decision(chunk_name):
    if not worker_health:
        return WORKER_IPS[0]

    prompt = f"Worker loads: {worker_health}. Which IP for {chunk_name}?"

    try:
        response = client.models.generate_content(
            model="gemini-1.5-flash",
            contents=prompt
        )
        decision = response.text.strip()

        for ip in WORKER_IPS:
            if ip in decision: return ip

        return WORKER_IPS[0]

    except Exception as e:

#        print(f"[AI ERROR] Decision failed: {e}")

        return WORKER_IPS[0]
# 3. GLOBAL VARIABLE (Fixes the NameError)
worker_health = {}
# Ensure your Worker IPs and Ports match your actual VMs
WORKER_IPS = ["192.168.64.12", "192.168.64.13"]
WORKER_CONFIG = {
    "192.168.64.11": 5001,  # Worker 1
    "192.168.64.12": 5002   # Worker 2
}

HEARTBEAT_PORT = 5005
VIDEO_FILE = "traffic_video.mp4"
CHUNK_SIZE = 1024 * 1024 * 2 # 2MB chunks

# Global dictionary to store real-time health data
worker_health = {}

# --- 2. HEARTBEAT LISTENER (Feedback Loop) ---
def listen_for_heartbeats():
    """Background thread that listens for CPU load updates from workers"""
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        s.bind(('0.0.0.0', HEARTBEAT_PORT))
        print(f"[STATUS] Master listening for heartbeats on port {HEARTBEAT_PORT}...")
        while True:
            try:
                data, addr = s.recvfrom(1024)
                msg = data.decode()
                if msg.startswith("HEALTH:"):
                    cpu_load = float(msg.split(":")[1])
                    worker_health[addr[0]] = cpu_load
            except Exception as e:
                print(f"[ERROR] Heartbeat Listener: {e}")

# Start the listener thread immediately
threading.Thread(target=listen_for_heartbeats, daemon=True).start()

# --- 3. AI SCHEDULER LOGIC ---
def get_ai_decision(chunk_name):
    """Consults Gemini to pick the best worker based on current load"""
    if not worker_health:
        print("[WARNING] No heartbeats received yet. Using default.")
        return WORKER_IPS[0]
    
    # The prompt for the AI to make a scheduling decision
    prompt = (f"Cluster Health: {worker_health}. "
              f"Which worker IP is best to process '{chunk_name}'? "
              "Choose the one with the lowest CPU load. "
              "Reply with ONLY the IP address.")
    
    try:
        response = model.generate_content(prompt)
        decision = response.text.strip()
        # Validation: ensure the AI returned a valid IP from our list
        if decision in worker_health:
            return decision
        return list(worker_health.keys())[0]
    except Exception as e:
      #  print(f"[AI ERROR] Decision failed: {e}")
        return list(worker_health.keys())[0]

# --- 4. MAIN EXECUTION (GFS Simulation) ---
def send_chunk(worker_ip, chunk_filename, port):
    """Sends a specific file chunk to a worker node via TCP"""
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.connect((worker_ip, port))
            with open(chunk_filename, "rb") as f:
                s.sendall(f.read())
            print(f"[SUCCESS] {chunk_filename} sent to {worker_ip}")
    except Exception as e:
        print(f"[FAILED] Could not send {chunk_filename} to {worker_ip}: {e}")

def main():
    if not os.path.exists(VIDEO_FILE):
        print(f"[ERROR] {VIDEO_FILE} not found!")
        return

    # Wait a few seconds for heartbeats to arrive
    print("[WAIT] Waiting for initial heartbeats from workers...")
    time.sleep(5)

    # Split and Distribute
    file_size = os.path.getsize(VIDEO_FILE)
    num_chunks = math.ceil(file_size / CHUNK_SIZE)
    
    with open(VIDEO_FILE, "rb") as f:
        for i in range(num_chunks):
            chunk_name = f"chunk{i:03d}.mp4"
            chunk_data = f.read(CHUNK_SIZE)
            
            with open(chunk_name, "wb") as chunk_file:
                chunk_file.write(chunk_data)
# --- ROUND ROBIN SETUP ---
# Use this line to force the Master to be "load-blind"
#for i in range(num_chunks):
    # This part must be shifted to the right!
    #target_ip = WORKER_IPS[i % len(WORKER_IPS)]
    
    # These must also be shifted to the right
    #target_port = WORKER_CONFIG.get(target_ip, 5002)
    #send_chunk(target_ip, chunk_name, target_port)




# --- ADD YOUR CODE BELOW THIS LINE ---
            
            # 1. Get Intelligent Decision from AI
            target_ip = get_ai_decision(chunk_name)
            
            # 2. Map the IP to the correct port (5001 or 5002)
            target_port = WORKER_CONFIG.get(target_ip, 5002)
            
            print(f"[AI] Decision: Sending {chunk_name} to {target_ip} (Port: {target_port})")
            
            # 3. Call the function with all three arguments
            send_chunk(target_ip, chunk_name, target_port)
            
            # --- ADD YOUR CODE ABOVE THIS LINE ---

            # Clean up local chunk after sending
            os.remove(chunk_name)
            
if __name__ == "__main__":
    main()
