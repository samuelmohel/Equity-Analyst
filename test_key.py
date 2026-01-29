# test_key.py
import os
from dotenv import load_dotenv
import google.generativeai as genai

load_dotenv()

key = os.getenv("GEMINI_API_KEY")
print(f"Testing Key: {key[:10]}...")

genai.configure(api_key=key)

try:
    # We use the most stable model for the test
    model = genai.GenerativeModel('gemini-1.5-flash')
    response = model.generate_content("Say 'System Operational'")
    print(f"✅ SUCCESS: {response.text}")
except Exception as e:
    print(f"❌ FAILURE: {e}")