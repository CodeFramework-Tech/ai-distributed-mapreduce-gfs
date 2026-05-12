import socket
import threading
import os
import math
import time
from google import genai

# --- 1. CONFIGURATION ---
# Use your actual API Key here
client = genai.Client(api_key="AIzaSyCz1dvWlR3E1D0MedOcUc6LoJwozr-QiuM")
MODEL_NAME = "gemini-2.5-flash"

VIDEO_FILE = "traffic_video.mp4"
CHUNK_SIZE = 1024 * 1024 * 2  # 2MB chunks
HEARTBEAT_PORT = 5005

# Worker configuration
WORKER_CONFIG = {
    "192.168.64.11": 5001,  # Worker 1
    "192.168.64.12": 5002   # Worker 2
}
WORKER_IPS = list(WORKER_CONFIG.keys())

# Global dictionary to store real-time health data
worker_health = {}

# --- 2. HEARTBEAT LISTENER (The Eyes of the AI) ---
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
                    # addr[0] is the IP address of the worker sending the heartbeat
                    worker_health[addr[0]] = cpu_load
            except Exception as e:
                print(f"[ERROR] Heartbeat Listener: {e}")

# Start the listener thread immediately
threading.Thread(target=listen_for_heartbeats, daemon=True).start()

# --- 3. AI SCHEDULER LOGIC (The Brain) ---
def get_ai_decision(chunk_name):
    """Consults Gemini to pick the best worker based on current load"""
    # If no heartbeats, we have no data to give the AI
    if not worker_health:
        print("[WARNING] No heartbeats received. Defaulting to Worker 1.")
        return WORKER_IPS[0]
    
    # We provide the AI with the list of ALL workers and their CURRENT CPU loads
    prompt = (
        f"You are a load balancer for a MapReduce cluster. "
        f"Current CPU Loads: {worker_health}. "
        f"Task: Process video segment '{chunk_name}'. "
        f"Rule: Pick the IP with the LOWEST CPU load to ensure better utilization. "
        f"If loads are equal, pick one randomly. "
        f"Response: Return ONLY the IP address (e.g., 192.168.64.11)."
    )
    
    try:
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt
        )
        decision = response.text.strip()
        
        # Security check: Make sure AI didn't hallucinate a random IP
        for ip in WORKER_IPS:
            if ip in decision:
                return ip
        
        # If AI response is weird, pick the one with the lowest load manually as fallback
        return min(worker_health, key=worker_health.get)
        
    except Exception as e:
        print(f"[AI ERROR] Decision failed: {e}. Using manual load check.")
        return min(worker_health, key=worker_health.get)

# --- 4. DATA TRANSFER ---
def send_chunk(worker_ip, chunk_filename, port):
    """Sends a specific file chunk to a worker node via TCP"""
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(10) # Don't wait forever
            s.connect((worker_ip, port))
            with open(chunk_filename, "rb") as f:
                s.sendall(f.read())
            return True
    except Exception as e:
        print(f"[FAILED] Could not send {chunk_filename} to {worker_ip}: {e}")
        return False

# --- 5. MAIN EXECUTION ---
def main():
    if not os.path.exists(VIDEO_FILE):
        print(f"[ERROR] {VIDEO_FILE} not found!")
        return

    print("[WAIT] Waiting 5 seconds for initial heartbeats...")
    time.sleep(5)

    file_size = os.path.getsize(VIDEO_FILE)
    num_chunks = math.ceil(file_size / CHUNK_SIZE)
    
    with open(VIDEO_FILE, "rb") as f:
        for i in range(num_chunks):
            chunk_name = f"chunk{i:03d}.mp4"
            chunk_data = f.read(CHUNK_SIZE)

            # Create the temporary chunk file
            with open(chunk_name, "wb") as chunk_file:
                chunk_file.write(chunk_data)

            # 1. Ask AI for the best IP
            target_ip = get_ai_decision(chunk_name)
            
            # 2. Get the port for that IP
            target_port = WORKER_CONFIG.get(target_ip)

            print(f"[AI] Decision: Sending {chunk_name} to {target_ip} (Load: {worker_health.get(target_ip, 'Unknown')}%)")

            # 3. Send the data
            success = send_chunk(target_ip, chunk_name, target_port)
            time.sleep(4)
            # Clean up local file
            if os.path.exists(chunk_name):
                os.remove(chunk_name)
            
            # Small delay to allow heartbeats to update between chunks
            time.sleep(1)

    print("[FINISH] All chunks distributed.")

if __name__ == "__main__":
    main()
