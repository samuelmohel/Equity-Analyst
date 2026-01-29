import google.generativeai as genai
import os
from dotenv import load_dotenv

# Load API Key
load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")
genai.configure(api_key=api_key)

print(f"--- TESTING API CONNECTION ---")
print(f"Key ends with: ...{api_key[-5:] if api_key else 'NONE'}")

# The list of models we want to test
candidates = [
    "gemini-2.0-flash",
    "gemini-2.0-flash-lite-preview-02-05",
    "gemini-1.5-flash",
    "gemini-1.5-flash-latest",
    "gemini-flash-latest",  # This is usually the safest fallback
    "gemini-pro"
]

for model_name in candidates:
    print(f"\n🔎 Testing Model: {model_name}...")
    try:
        model = genai.GenerativeModel(model_name)
        # Attempt a simple generation (not chat) to test connection
        response = model.generate_content("Say 'OK'")
        print(f"   ✅ SUCCESS! This model works.")
        print(f"   📝 Output: {response.text.strip()}")
        break # We found a winner!
    except Exception as e:
        error_msg = str(e).lower()
        if "404" in error_msg:
            print(f"   ❌ 404 NOT FOUND (Name is wrong for this library version)")
        elif "429" in error_msg:
            print(f"   ❌ 429 QUOTA EXCEEDED (Free tier limit hit)")
        else:
            print(f"   ❌ ERROR: {e}")

print("\n------------------------------")