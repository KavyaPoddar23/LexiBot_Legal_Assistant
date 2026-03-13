import os
from dotenv import load_dotenv

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")

GROQ_MODEL = "llama-3.3-70b-versatile"

CHUNK_SIZE = 500
CHUNK_OVERLAP = 50

CONCISE_INSTRUCTION = "Reply in 2-3 sentences only. Be direct and to the point."
DETAILED_INSTRUCTION = "Give a thorough and well explained answer with examples where relevant."
