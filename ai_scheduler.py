import google.generativeai as genai

# Replace with your actual Gemini API Key
genai.configure(api_key="YOUR_GEMINI_API_KEY")
model = genai.GenerativeModel('gemini-1.5-flash')

def get_ai_decision(worker_list, chunk_name):
    """Asks Gemini to pick the best worker based on simulated load."""
    # In a real setup, you'd pass actual CPU/RAM stats here
    prompt = f"""
    You are an OS Scheduler. We have these workers: {worker_list}. 
    We need to process video chunk: {chunk_name}.
    Pick the best worker ID to balance the load. 
    Respond with ONLY the worker ID (e.g., Worker_1).
    """
    try:
        response = model.generate_content(prompt)
        return response.text.strip()
    except:
        return worker_list[0]['id'] # Fallback to first worker