import sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parent))

from chromadb import PersistentClient
from src.config import DB_DIR

try:
    print("Connecting to local ChromaDB...")
    chroma_client = PersistentClient(path=DB_DIR)
    collection = chroma_client.get_collection(name="regulatory_docs")
    print("Collection count:", collection.count())
    
    results = collection.query(
        query_texts=["what is VAT?"],
        n_results=2 
    )
    print("Results:", results)
except Exception as e:
    import traceback
    traceback.print_exc()
