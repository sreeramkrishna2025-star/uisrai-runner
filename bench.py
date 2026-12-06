# Generic prompt, koi trading data nahi. Sirf speed naapta hai.
import sys, time
from llama_cpp import Llama
PROMPT = "Explain in five short sentences what a demand and supply zone is in stock charts."
for path in sys.argv[1:]:
    t0 = time.time(); llm = Llama(model_path=path, n_ctx=2048, n_threads=4, verbose=False); load = time.time() - t0
    t1 = time.time(); out = llm.create_chat_completion(messages=[{"role": "user", "content": PROMPT}], max_tokens=200, temperature=0.2); dt = time.time() - t1
    u = out["usage"]; print(f"{path}: load {load:.0f}s | prompt {u['prompt_tokens']} tok | generated {u['completion_tokens']} tok in {dt:.0f}s = {u['completion_tokens']/dt:.1f} tok/s")
