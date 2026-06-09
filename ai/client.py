import os
from pathlib import Path
from dotenv import load_dotenv
from groq import Groq


load_dotenv(Path(__file__).parent.parent / ".env")


_client = None


def get_client() -> Groq:
    global _client
    if _client is None:
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            raise ValueError(
                "GROQ_API_KEY environment variable not set. "
                "Create a .env file with GROQ_API_KEY=your_key or set it in your shell."
            )
        _client = Groq(api_key=api_key)
    return _client


CHAT_MODEL = "llama-3.3-70b-versatile"
EMBED_MODEL = "llama-3.1-8b-instant"
