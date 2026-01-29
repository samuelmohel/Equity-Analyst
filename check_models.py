import google.generativeai as genai
from src.config import config

# Configure using your current key
genai.configure(api_key=config.GEMINI_API_KEY)

print(f"\n--- Checking Access for Key starting with: {config.GEMINI_API_KEY[:5]}... ---")

try:
    print("Querying Google for available models...")
    models = list(genai.list_models())
    
    found_any = False
    print("\n✅ YOU HAVE ACCESS TO THESE MODELS:")
    for m in models:
        if 'generateContent' in m.supported_generation_methods:
            print(f"   * {m.name}")
            found_any = True
            
    if not found_any:
        print("\n❌ CRITICAL: No text-generation models found for this API Key.")
        print("   Solution: Create a new API Key in a NEW Project.")
        
except Exception as e:
    print(f"\n❌ CONNECTION ERROR: {e}")