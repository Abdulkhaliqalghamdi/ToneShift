import os
from dotenv import load_dotenv
load_dotenv()
MODEL_PATH = os.getenv("MODEL_PATH", "Qwen/Qwen3-4B")
MAX_NEW_TOKENS = int(os.getenv("MAX_NEW_TOKENS", "500"))
TEMPERATURE = float(os.getenv("TEMPERATURE", "0.2"))
