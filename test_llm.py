import sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parent))

from src.llm_engine import get_llm

try:
    print("Getting LLM...")
    llm = get_llm()
    print("Sending prompt...")
    response = llm.create_chat_completion(
        messages=[
            {"role": "system", "content": "You are an AI."},
            {"role": "user", "content": "What is 1+1?"}
        ],
        max_tokens=10,
        temperature=0.1
    )
    print("Response:", response)
except Exception as e:
    import traceback
    traceback.print_exc()
