from langchain_google_genai import ChatGoogleGenerativeAI
from core.config import Config


def get_llm():
    if not Config.GOOGLE_API_KEY:
        raise ValueError("GOOGLE_API_KEY is not set")

    return ChatGoogleGenerativeAI(
        model="gemini-2.5-flash",
        google_api_key=Config.GOOGLE_API_KEY,
        temperature=0
    )