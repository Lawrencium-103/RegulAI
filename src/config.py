import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent

MODEL_PATH = os.getenv("MODEL_PATH", str(BASE_DIR / "models" / "phi-3-mini-4k-instruct-Q4_K_M.gguf"))
DB_DIR = os.getenv("DB_DIR", str(BASE_DIR / "db"))
DATA_DIR = os.getenv("DATA_DIR", str(BASE_DIR / "data"))