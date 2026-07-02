import sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parent.parent))

from sentence_transformers import SentenceTransformer
import numpy as np

embedder = SentenceTransformer('all-MiniLM-L6-v2')

CALC_EXEMPLARS = [
    "calculate tax liability", "compute PAYE for employee", 
    "how much VAT do I owe", "math calculation for taxes"
]
SEARCH_EXEMPLARS = [
    "what is the definition of VAT", "explain the CBN KYC guidelines", 
    "what does the Nigerian Labour Act say", "show me the rule on corporate taxes"
]

calc_vectors = embedder.encode(CALC_EXEMPLARS, normalize_embeddings=True)
search_vectors = embedder.encode(SEARCH_EXEMPLARS, normalize_embeddings=True)

def route_query(user_query: str) -> str:
    query_vector = embedder.encode([user_query], normalize_embeddings=True)[0]
    
    max_calc_score = np.max(np.dot(calc_vectors, query_vector))
    max_search_score = np.max(np.dot(search_vectors, query_vector))
    
    if max_calc_score > max_search_score and max_calc_score > 0.35:
        return "math_agent"
    return "rag_agent"