import sys
import os
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parent.parent))

from pypdf import PdfReader
from chromadb import PersistentClient
from src.config import DATA_DIR, DB_DIR

def simple_text_splitter(text, chunk_size=500, chunk_overlap=100):
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunks.append(text[start:end])
        start += chunk_size - chunk_overlap
    return chunks

def run_ingestion():
    print("Connecting to local ChromaDB...")
    chroma_client = PersistentClient(path=DB_DIR)
    collection = chroma_client.get_or_create_collection(name="regulatory_docs")
    
    docs = []
    
    print(f"Scanning {DATA_DIR} for PDFs...")
    for root, _, files in os.walk(DATA_DIR):
        for file in files:
            if file.endswith(".pdf"):
                file_path = os.path.join(root, file)
                print(f"Reading: {file}")
                try:
                    reader = PdfReader(file_path)
                    full_text = ""
                    for page in reader.pages:
                        full_text += page.extract_text() + "\n"
                    
                    chunks = simple_text_splitter(full_text, chunk_size=500, chunk_overlap=100)
                    
                    for i, chunk in enumerate(chunks):
                        if chunk.strip():
                            docs.append({
                                "id": f"{file}_{i}",
                                "text": chunk,
                                "metadata": {"source": file}
                            })
                except Exception as e:
                    print(f"Failed to read {file}: {e}")

    if not docs:
        print("ERROR: No PDFs found. Put PDFs in the /data/ folder first!")
        return

    print(f"Found {len(docs)} text chunks. Adding to database (this takes a minute)...")
    
    collection.add(
        ids=[doc["id"] for doc in docs],
        documents=[doc["text"] for doc in docs],
        metadatas=[doc["metadata"] for doc in docs]
    )
    
    print("Ingestion Complete! You can now run the UI.")

if __name__ == "__main__":
    run_ingestion()