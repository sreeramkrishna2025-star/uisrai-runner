# Private repo ki rank.json ke har pick ke liye local model (21 Dec se Qwen3-30B-A3B) se 2 vakya ki Hinglish wajah likhta hai. FAISLA (entry/SL/score) Python ke data se aata hai, model kuch nahi badalta.
# LOG ME KUCH PRINT NAHI HOTA (sirf ginti): public log sabko dikhta hai. Output sirf file me jaata hai, jo private repo me push hoti hai.
import sys, json, re
from llama_cpp import Llama
src, dst, model = sys.argv[1], sys.argv[2], sys.argv[3]
MNAME = model.split("/")[-1].replace(".gguf", ""); QWEN3 = "qwen3" in MNAME.lower()
d = json.load(open(src)); rows = d.get("rows", [])[:20]
llm = Llama(model_path=model, n_ctx=2048, n_threads=4, verbose=False)
SYS = ("Tum ek trading helper ho. Diye gaye facts se sirf 2 chhote vakya me aasaan Hinglish (Roman Hindi) me likho ki ye pick kyu dikha. "
       "Sirf wahi numbers likho jo diye gaye hain. Koi naya number, salah ya order mat likho: kharido, becho, lo, karo, rakho jaise shabd bilkul nahi. Sirf batao: kaun sa timeframe, kaun sa zone pattern, entry, SL aur risk % kitna hai. Kisi chance/probability ya liquidity ki baat mat karo.")
def tmpl(r):
    return f"{r['tf']} {r['pattern']} zone: entry {r['entry']}, SL {r['sl']} (risk {r['risk_pct']}%)."
out = {}; ok = fb = 0
for r in rows:
    f = {k: r.get(k) for k in ("tf", "pattern", "score", "entry", "sl", "risk_pct")}
    allowed = {str(v).rstrip("0").rstrip(".") for v in f.values() if isinstance(v, (int, float))} | {"1", "2", "3"}
    try:
        t = llm.create_chat_completion(messages=[{"role": "system", "content": SYS}, {"role": "user", "content": json.dumps(f) + (" /no_think" if QWEN3 else "")}], max_tokens=160, temperature=0.2)["choices"][0]["message"]["content"]
        t = re.sub(r"<think>.*?</think>", "", t, flags=re.S).strip().replace("\n", " ")
        bad = [n for n in set(re.findall(r"\d+(?:\.\d+)?", t)) if n.rstrip("0").rstrip(".") not in allowed]
        good = t and not bad and "{" not in t and len(t) < 400 and not re.search(r"(buy|sell|kharid|becho|bech|\blo\b|karo|rakho|rakh|chance|probab|liquid)", t, re.I) and len(re.findall(r"\.(?!\d)", t)) <= 3
    except Exception:
        good = False
    out[r["sym"]] = {"note": t if good else tmpl(r), "by": "ai" if good else "template"}
    ok += bool(good); fb += (not good)
json.dump({"asof": d.get("asof"), "model": MNAME, "notes": out}, open(dst, "w"), ensure_ascii=False)
print(f"picks {len(rows)} | model note {ok} | template fallback {fb}")  # 21 Dec: dashamlav ke point ab vakya nahi gine jaate
