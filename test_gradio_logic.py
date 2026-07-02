import sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parent))

from ui.app import handle_general_chat

print("Testing handle_general_chat with 'What is VAT?'...")
msg, hist = handle_general_chat("What is VAT?", [])
print("Result message textbox:", repr(msg))
print("Result history:", repr(hist))
