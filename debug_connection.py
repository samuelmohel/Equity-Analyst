import google.generativeai as genai
import os
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")
genai.configure(api_key=api_key)

print(f"--- TESTING API CONNECTION ---")
candidates = [
    "gemini-1.5-flash",
    "gemini-1.5-flash-latest",
    "gemini-flash-latest",
    "gemini-pro",
    "gemini-1.5-pro-latest"
]

for model_name in candidates:
    print(f"\n?? Testing Model: {model_name}...")
    try:
        model = genai.GenerativeModel(model_name)
        response = model.generate_content("Say OK")
        print(f"   ? SUCCESS! This model works.")
        break
    except Exception as e:
        print(f"   ? FAILED: {e}")

