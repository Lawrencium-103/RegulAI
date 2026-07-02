from chromadb import PersistentClient
from src.config import DB_DIR
from src.llm_engine import get_llm

def rag_agent(user_query: str, history: list = None) -> str:
    llm = get_llm()
    
    chroma_client = PersistentClient(path=DB_DIR)
    collection = chroma_client.get_collection(name="regulatory_docs")
    
    # Improve search for follow-up questions by prepending the last user message
    search_query = user_query
    if history and len(history) > 0:
        last_msg = history[-2] if len(history) >= 2 else history[-1]
        last_user_text = last_msg["content"] if isinstance(last_msg, dict) else last_msg[0]
        search_query = f"{last_user_text} {user_query}"
        
    results = collection.query(
        query_texts=[search_query],
        n_results=3 
    )
    
    context = ""
    if results['documents'] and results['documents'][0]:
        context = "\n\n".join(results['documents'][0])
    
    lang = "Nigerian Pidgin" if "pidgin" in user_query.lower() else "formal English"
    
    messages = [
        {"role": "system", "content": f"You are RegulAI, a helpful compliance AI. Answer comprehensively in {lang} based ONLY on the provided context. If the context doesn't contain the answer, say so."}
    ]
    
    if history:
        for msg in history[-4:]: # Keep last 2 turns to save context space
            if isinstance(msg, dict):
                messages.append(msg)
            else:
                messages.append({"role": "user", "content": msg[0]})
                messages.append({"role": "assistant", "content": msg[1]})
                
    messages.append({"role": "user", "content": f"Context:\n{context}\n\nQuestion: {user_query}"})
    
    response = llm.create_chat_completion(
        messages=messages,
        max_tokens=400,
        temperature=0.1
    )
    
    return response["choices"][0]["message"]["content"].strip()