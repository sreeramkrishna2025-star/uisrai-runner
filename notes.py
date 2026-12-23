# Private repo (app/) ke Daily rank picks ke liye: FAISLA Python se (app/pipeline/ai/faisla.py, private), model sirf 1-2 line Hinglish wajah likhta hai.
# 21 Dec 2026: user ne "B" (faisla + wajah) chuna. Model: Qwen3-30B-A3B (teach test me 0 galti).
# LOG ME KUCH PRINT NAHI HOTA (sirf ginti): public log sabko dikhta hai. Output sirf file me jaata hai, jo private repo me push hoti hai.
import sys, os, json, re
sys.path.insert(0, os.path.join("app", "pipeline", "ai"))
from faisla import faisle, tathya          # private repo ka code (checkout ke baad hi milta hai)
from llama_cpp import Llama

web, dst, model = sys.argv[1], sys.argv[2], sys.argv[3]
MNAME = os.path.basename(model).replace(".gguf", ""); QWEN3 = "qwen3" in MNAME.lower()
V3 = ("SETUP BANA", "INTEZAAR", "BACHHO")
SYS = """Tum ek teacher ho jo swing trader ko ek stock ka haal aasaan Hinglish (Roman Hindi) me samjhate ho.
FAISLA aur saare tathya pehle se diye hain. Tum KHUD kuch tay nahi karte, sirf 1-2 chhote vakya me wajah likhte ho.
Niyam:
- Jawab faisle ke shabd se shuru karo (jaise "INTEZAAR: ..."). Baaki do faislon ke shabd bilkul mat likho, "nahi" ke saath bhi nahi.
- Sirf wahi numbers likho jo tathya me hain. Naya number, naya rule, salah ya order mat likho (kharido, becho, lagao jaise shabd nahi).
- UPAR/NEECHE wahi likho jo tathya me hai. Trend wahi likho jo tathya me hai.
- Faisle ki wajah tathya ke "wajah:" hisse me di hai: wahi likho, apni taraf se nayi wajah mat banao. "wajah" na ho (SETUP BANA) to: bhaav entry ke paas hai aur trend saath hai.
- Kamzor point ki ginti wahi likho jo tathya me hai. Ginti 0 se zyada ho to "koi kamzor point nahi" kabhi mat likho."""
EX = [
 ("tathya: weekly zone, GTF Daily=Up, bhaav entry se 0.9% UPAR, entry 2565, SL 2262.13, kamzor point 0. faisla=SETUP BANA",
  "SETUP BANA: bhaav entry 2565 ke paas (0.9% upar) hai aur GTF Daily Up hai. SL 2262.13, koi kamzor point nahi."),
 ("tathya: quarterly zone, GTF Monthly=Up, bhaav entry se 6.4% UPAR, entry 300.0, SL 250.0, kamzor point 1 (P/E mehnga), wajah: bhaav entry se 6.4% upar, abhi door. faisla=INTEZAAR",
  "INTEZAAR: bhaav entry 300.0 se 6.4% upar hai, abhi door hai. GTF Monthly Up hai, bhaav entry ke paas aaye tab dekhna."),
 ("tathya: daily zone, GTF Daily=Down, bhaav entry se 0.5% NEECHE, entry 80.0, SL 74.0, kamzor point 2 (karza zyada, promoter ghata), wajah: GTF Daily Down. faisla=BACHHO",
  "BACHHO: GTF Daily Down hai, isliye rule me trade nahi banta. Karza zyada aur promoter ghata, ye 2 kamzor point bhi hain."),
]
BAN = re.compile(r"(buy|sell|kharid|becho|bech|lagao|order|chance|probab|guarantee)", re.I)


def nums(t):
    return {n.rstrip("0").rstrip(".") for n in re.findall(r"\d+(?:\.\d+)?", t)}


def template(x):
    t = tathya("", x).split(". faisla=")[0].replace("tathya: ", "")
    return f"{x['verdict']}: {t}."


asof, F = faisle(web, top=20)
if not F:
    sys.exit("faisla nahi bana (rank.json nahi mila ya khali) - purani file nahi badli")
llm = Llama(model_path=model, n_ctx=4096, n_threads=4, verbose=False)
out = {}; ok = fb = retry = 0
for s, x in F.items():
    t_in = tathya(s, x); allowed = nums(t_in) | {"1", "2", "3", "4", "5"}
    good, txt, why = False, "", []
    def check(txt):
        up = txt.upper(); w = []
        if not txt or not up.startswith(x["verdict"]): w.append("jawab %s shabd se shuru karo" % x["verdict"])
        oth = [v for v in V3 if v != x["verdict"] and v in up]
        if oth: w.append("%s shabd bilkul mat likho, sirf %s" % (" / ".join(oth), x["verdict"]))
        if nums(txt) - allowed: w.append("sirf tathya ke number likho, naya number mat banao")
        if BAN.search(txt): w.append("mana kiye gaye shabd mat likho")
        if len(txt) >= 360 or len(re.findall(r"\.(?!\d)", txt)) > 3: w.append("chhota likho, 2-3 vakya")
        if x["kamzor"] > 0 and re.search(r"(koi|ek bhi) kamzor point nahi", txt, re.I): w.append("kamzor point %d hain, 'koi kamzor point nahi' mat likho" % x["kamzor"])
        if x["kamzor"] == 0 and re.search(r"[1-9] kamzor point", txt, re.I): w.append("kamzor point 0 hain")
        return w
    try:
        msgs = [{"role": "system", "content": SYS}]
        for u, a in EX:
            msgs += [{"role": "user", "content": u}, {"role": "assistant", "content": a}]
        msgs.append({"role": "user", "content": t_in + (" /no_think" if QWEN3 else "")})
        for tr in range(2):  # galti ho to ek baar galti batakar dobara; phir bhi galat to template
            txt = llm.create_chat_completion(messages=msgs, max_tokens=140, temperature=0.1)["choices"][0]["message"]["content"]
            txt = re.sub(r"<think>.*?</think>", "", txt, flags=re.S).strip().replace("\n", " ")
            why = check(txt); good = not why
            if good: break
            retry += tr == 0
            msgs += [{"role": "assistant", "content": txt},
                     {"role": "user", "content": "Galti: " + "; ".join(why) + ". Faisla " + x["verdict"] + " hi hai. Dobara likho." + (" /no_think" if QWEN3 else "")}]
    except Exception:
        good = False
    out[s] = {"verdict": x["verdict"], "note": txt if good else template(x), "by": "ai" if good else "template",
              "trend": f"GTF {x['trend_frame']} {x['trend']}", "gap": x["gap"], "kamzor": x["kamzor"]}
    ok += good; fb += (not good)
json.dump({"asof": asof, "model": MNAME, "kind": "faisla+wajah", "notes": out}, open(dst, "w"), ensure_ascii=False)
print(f"picks {len(F)} | model note {ok} | dobara likhwaya {retry} | template fallback {fb}")
