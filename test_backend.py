import sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parent))

from src.router import route_query
from src.rag_agent import rag_agent
from src.math_agent import math_agent

print("Testing route...")
route = route_query("what is VAT?")
print("Route:", route)

if route == "rag_agent":
    print("Testing rag...")
    try:
        print(rag_agent("what is VAT?"))
    except Exception as e:
        import traceback
        traceback.print_exc()
else:
    print("Testing math...")
    try:
        print(math_agent("what is VAT?"))
    except Exception as e:
        import traceback
        traceback.print_exc()
