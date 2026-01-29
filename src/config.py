import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # We are defining the Gemini Key here so the Agent can find it
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
    SEC_EMAIL = os.getenv("SEC_EMAIL")

    @classmethod
    def validate(cls):
        # This ensures the code crashes nicely if you forget the key in .env
        if not cls.GEMINI_API_KEY:
            raise ValueError("Missing GEMINI_API_KEY in .env file. Please check your .env file.")
        if not cls.SEC_EMAIL:
            raise ValueError("Missing SEC_EMAIL in .env file. Please check your .env file.")

# Run validation immediately when imported
Config.validate()
config = Config()