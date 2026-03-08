
import google.generativeai as genai
import os
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    # Try reading from settings.json if .env is missing key
    import json
    try:
        with open("settings.json", "r") as f:
            settings = json.load(f)
            api_key = settings.get("gemini_api_key")
    except:
        pass

if not api_key:
    print("API Key not found!")
    exit()

genai.configure(api_key=api_key)

print("Listing available models:")
try:
    for m in genai.list_models():
        if 'generateContent' in m.supported_generation_methods:
            print(f"- {m.name}")
except Exception as e:
    print(f"Error: {e}")
