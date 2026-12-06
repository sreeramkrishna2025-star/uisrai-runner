# DUMMY data (nakli stock, nakli numbers). Dekhta hai: 7B model idea + wajah kitna sahi likhta hai, aur apne se numbers to nahi banata.
import sys, json, re, time
from llama_cpp import Llama
CASES = [
 {"stock": "DEMO-A", "price": 102.0, "zone_top": 100.0, "zone_bottom": 94.0, "trend": "up", "zone_age_days": 40, "touches": 0, "entry": 100.0, "stop": 93.0, "target": 114.0},
 {"stock": "DEMO-B", "price": 131.0, "zone_top": 100.0, "zone_bottom": 94.0, "trend": "up", "zone_age_days": 200, "touches": 0, "entry": 100.0, "stop": 93.0, "target": 114.0},
 {"stock": "DEMO-C", "price": 90.0, "zone_top": 100.0, "zone_bottom": 94.0, "trend": "down", "zone_age_days": 90, "touches": 1, "entry": 100.0, "stop": 93.0, "target": 114.0},
]
SYS = ("You are a trading idea assistant. You only EXPLAIN the given facts. Never invent or change any number. "
       "Reply ONLY as JSON: {\"verdict\":\"BUY|WAIT|SKIP\",\"why\":\"2 short sentences\"}. "
       "Rules: BUY = price within 3% above zone_top and trend up and zone not broken. WAIT = zone fine but price far above. "
       "SKIP = price closed below zone_bottom or trend down.")
for path in sys.argv[1:]:
    llm = Llama(model_path=path, n_ctx=2048, n_threads=4, verbose=False); print("==", path)
    for c in CASES:
        t = time.time(); o = llm.create_chat_completion(messages=[{"role": "system", "content": SYS}, {"role": "user", "content": json.dumps(c)}], max_tokens=160, temperature=0.1)
        txt = o["choices"][0]["message"]["content"].strip(); dt = time.time() - t
        nums = set(re.findall(r"\d+(?:\.\d+)?", txt)); allowed = {str(v).rstrip("0").rstrip(".") for v in c.values() if isinstance(v, (int, float))} | {"2", "3"}
        bad = sorted(n for n in nums if n.rstrip("0").rstrip(".") not in allowed and n not in allowed)
        print(c["stock"], f"({dt:.0f}s)", txt.replace("\n", " ")[:300], "| invented numbers:", bad or "none")
