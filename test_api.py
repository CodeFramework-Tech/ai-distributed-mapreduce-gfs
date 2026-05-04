from google import genai

client = genai.Client(api_key="AIzaSyD032wKBfwLlZtW4CUs2M2E6arRZyw0jj4")

response = client.models.generate_content(
    model="gemini-1.5-flash-latest",
    contents="Hello"
)

print(response.text)

