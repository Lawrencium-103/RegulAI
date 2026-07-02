import multiprocessing
from llama_cpp import Llama
from src.config import MODEL_PATH

def get_llm():
    # Use all available CPU cores minus 1 for responsiveness (minimum 2)
    n_threads = max(2, multiprocessing.cpu_count() - 1)

    if not hasattr(get_llm, 'model'):
        print(f"  Loading Phi-3 Mini into RAM (using {n_threads} CPU threads)...")
        get_llm.model = Llama(
            model_path=MODEL_PATH,
            n_ctx=2048,
            n_threads=int(n_threads),
            n_gpu_layers=0,
            verbose=False
        )
    return get_llm.model