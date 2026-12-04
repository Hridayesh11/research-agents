from dotenv import dotenv_values
from google import genai
from google.genai import types

api_key = dotenv_values(".env").get("GEMINI_API_KEY")
if not api_key:
    raise SystemExit("GEMINI_API_KEY is missing or empty in .env.")

with genai.Client(api_key=api_key) as client:
    response = client.models.generate_content(
        model="gemini-2.5-flash-lite",
        contents="Use Google Search to find one recent USDA example of AI in agriculture.",
        config=types.GenerateContentConfig(
            tools=[types.Tool(google_search=types.GoogleSearch())],
        ),
    )

print(response.text)

if not response.candidates:
    raise SystemExit("Gemini returned no answer to check.")

metadata = response.candidates[0].grounding_metadata
sources = []

if metadata:
    for source in metadata.grounding_chunks or []:
        if source.web and source.web.uri:
            sources.append(source.web.uri)

print(f"\nWeb sources returned: {len(sources)}")
for url in sources:
    print(url)