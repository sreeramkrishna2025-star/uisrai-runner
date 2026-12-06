# Private repo ki rank.json ke har pick ke liye 14B model se 2 vakya ki Hinglish wajah likhta hai. FAISLA (entry/SL/score) Python ke data se aata hai, model kuch nahi badalta.
# LOG ME KUCH PRINT NAHI HOTA (sirf ginti): public log sabko dikhta hai. Output sirf file me jaata hai, jo private repo me push hoti hai.
import sys, json, re
from llama_cpp import Llama
src, dst, model = sys.argv[1], sys.argv[2], sys.argv[3]
d = json.load(open(src)); rows = d.get("rows", [])[:20]
llm = Llama(model_path=model, n_ctx=2048, n_threads=4, verbose=False)
SYS = ("Tum ek trading helper ho. Diye gaye facts se sirf 2 chhote vakya me aasaan Hinglish (Roman Hindi) me likho ki ye pick kyu dikha. "
       "Sirf wahi numbers likho jo diye gaye hain. Koi naya number, salah ya 'buy karo' jaisa order mat likho.")
def tmpl(r):
    return f"{r['tf']} {r['pattern']} zone: entry {r['entry']}, SL {r['sl']} (risk {r['risk_pct']}%)."
out = {}; ok = fb = 0
for r in rows:
    f = {k: r.get(k) for k in ("tf", "pattern", "score", "pct", "entry", "sl", "risk_pct", "liq_cr")}
    allowed = {str(v).rstrip("0").rstrip(".") for v in f.values() if isinstance(v, (int, float))} | {"1", "2", "3"}
    try:
        t = llm.create_chat_completion(messages=[{"role": "system", "content": SYS}, {"role": "user", "content": json.dumps(f)}], max_tokens=120, temperature=0.2)["choices"][0]["message"]["content"].strip().replace("\n", " ")
        bad = [n for n in set(re.findall(r"\d+(?:\.\d+)?", t)) if n.rstrip("0").rstrip(".") not in allowed]
        good = t and not bad and "{" not in t and len(t) < 400 and not re.search(r"\b(buy|sell)\b", t, re.I)
    except Exception:
        good = False
    out[r["sym"]] = {"note": t if good else tmpl(r), "by": "ai14b" if good else "template"}
    ok += bool(good); fb += (not good)
json.dump({"asof": d.get("asof"), "model": "Qwen2.5-14B-Instruct-Q4_K_M", "notes": out}, open(dst, "w"), ensure_ascii=False)
print(f"picks {len(rows)} | model note {ok} | template fallback {fb}")
