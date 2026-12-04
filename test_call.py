from dotenv import dotenv_values
from google import genai

api_key = dotenv_values(".env").get("GEMINI_API_KEY")
if not api_key:
    raise SystemExit("GEMINI_API_KEY is missing or empty in .env.")

with genai.Client(api_key=api_key) as client:
    response = client.models.generate_content(
        model="gemini-3.1-flash-lite",
        contents="Reply with exactly these words: Hello from Gemini!",
    )

print(response.text)