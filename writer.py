# DUMMY data. Python faisla karta hai (verdict), model SIRF wajah saaf Hinglish me likhta hai. Check: verdict badla? naye numbers banaye?
import sys, json, re, time
from llama_cpp import Llama
def decide(c):
    if c["trend"] == "down" or c["price"] < c["zone_bottom"]: return "SKIP"
    return "BUY" if c["price"] <= c["zone_top"] * 1.03 else "WAIT"
CASES = [
 {"stock": "DEMO-A", "price": 102.0, "zone_top": 100.0, "zone_bottom": 94.0, "trend": "up", "entry": 100.0, "stop": 93.0, "target": 114.0},
 {"stock": "DEMO-B", "price": 131.0, "zone_top": 100.0, "zone_bottom": 94.0, "trend": "up", "entry": 100.0, "stop": 93.0, "target": 114.0},
 {"stock": "DEMO-C", "price": 90.0, "zone_top": 100.0, "zone_bottom": 94.0, "trend": "down", "entry": 100.0, "stop": 93.0, "target": 114.0},
 {"stock": "DEMO-D", "price": 100.5, "zone_top": 100.0, "zone_bottom": 94.0, "trend": "up", "entry": 100.0, "stop": 93.0, "target": 114.0},
]
SYS = ("Tum ek trading helper ho. Tumhe diya gaya FAISLA (verdict) badalna nahi hai. Sirf 2 chhote vakya me aasaan Hinglish (Roman Hindi) me wajah likho. "
       "Sirf wahi numbers likho jo diye gaye hain, koi naya number mat banao. Verdict ka shabd (BUY/WAIT/SKIP) wajah me ek baar likho.")
for path in sys.argv[1:]:
    llm = Llama(model_path=path, n_ctx=2048, n_threads=4, verbose=False); print("==", path)
    for c in CASES:
        v = decide(c); facts = dict(c, verdict=v); t = time.time()
        o = llm.create_chat_completion(messages=[{"role": "system", "content": SYS}, {"role": "user", "content": json.dumps(facts) + (" /no_think" if "qwen3" in path.lower() else "")}], max_tokens=140, temperature=0.2)
        txt = re.sub(r"<think>.*?</think>", "", o["choices"][0]["message"]["content"], flags=re.S).strip().replace("\n", " "); dt = time.time() - t
        allowed = {str(x).rstrip("0").rstrip(".") for x in c.values() if isinstance(x, (int, float))} | {"2", "3"}
        bad = sorted(n for n in set(re.findall(r"\d+(?:\.\d+)?", txt)) if n.rstrip("0").rstrip(".") not in allowed)
        others = [w for w in ("BUY", "WAIT", "SKIP") if w != v and w in txt.upper().split() or (w != v and re.search(r"\b" + w + r"\b", txt.upper()))]
        print(c["stock"], "python:", v, f"({dt:.0f}s)", "|", txt[:260], "| naye numbers:", bad or "none", "| doosra verdict:", others or "none")
