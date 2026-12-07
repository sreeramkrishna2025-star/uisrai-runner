# ASLI scanner data (private repo se, token ke saath) par rulebook-prompt test. PUBLIC LOG me sirf ginti; asli output private repo ki ci-logs branch me.
import sys, json, re, time, os, types
sys.modules.setdefault("llama_cpp", None) if False else None
src = open("teach.py").read().split("for path in sys.argv")[0]
exec(src)
APP = sys.argv[2]; path = sys.argv[1]
items = []
for x in json.load(open(APP + "/web/mbz.json"))["s"]:
    items.append(dict(rule=x["v"], sym=x["y"], p=x["p"], en=x["en"], sl=x["sl"], tg=x["tg"], tr=x.get("tr", "-")))
g = json.load(open(APP + "/web/gtf2scan.json"))["s"]
seen = set()
for x in sorted(g, key=lambda a: (a["v"] not in ("WIT", "QIT"), a["gap"])):
    if (x["v"], x["y"]) in seen: continue
    seen.add((x["v"], x["y"])); items.append(dict(rule=x["v"], sym=x["y"], p=x["p"], en=x["en"], sl=x["sl"], tg=x["tg"], tr=x.get("tr", "-")))
r = random.Random(3); head = items[:4]; rest = items[4:]; r.shuffle(rest); items = head + rest[:16]
GF = {"WIT": "Daily", "MIT": "Weekly", "QIT": "Monthly", "HIT": "Quarterly", "YIT": "Half-yearly"}
rows = []
from llama_cpp import Llama
llm = Llama(model_path=path, n_ctx=4096, n_threads=4, verbose=False); bad = dict(verdict=0, number=0, direction=0, rule=0); out = []
for it in items:
    gap = round((it["p"] / it["en"] - 1) * 100, 1); d = "UPAR" if gap > 0.05 else ("NEECHE" if gap < -0.05 else "barabar")
    trd = it["tr"] if it["tr"] in ("Up", "Sideways", "Down") else None
    v = "BACHHO" if (trd == "Down" or it["p"] < it["sl"]) else ("INTEZAAR" if gap > 2 else "SETUP BANA")
    gt = f"GTF {GF[it['rule']]}={trd}" if trd else "GTF trend data me nahi"
    t = f"tathya: rule={it['rule']}, {gt}, bhaav entry se {abs(gap)}% {d}, entry {it['en']}, SL {it['sl']}, target {it['tg']}, bhaav {it['p']}. faisla={v}"
    nums = {str(x).rstrip("0").rstrip(".") for x in (abs(gap), it["en"], it["sl"], it["tg"], it["p"], 2, 3, 4)}
    msgs = [{"role": "system", "content": RB}]
    for u, a in EX: msgs += [{"role": "user", "content": u}, {"role": "assistant", "content": a}]
    msgs.append({"role": "user", "content": t + (" /no_think" if "qwen3" in path.lower() else "")})
    o = llm.create_chat_completion(messages=msgs, max_tokens=120, temperature=0.1)
    txt = re.sub(r"<think>.*?</think>", "", o["choices"][0]["message"]["content"], flags=re.S).strip().replace("\n", " "); up = txt.upper(); e = []
    if v not in up: e.append("verdict-shabd-nahi"); bad["verdict"] += 1
    if any(w in up for w in ("SETUP BANA", "INTEZAAR", "BACHHO") if w != v): e.append("DOOSRA-verdict"); bad["verdict"] += 1
    nn = sorted(n for n in set(re.findall(r"\d+(?:\.\d+)?", txt)) if n.rstrip("0").rstrip(".") not in nums)
    if nn: e.append("naya-number:" + ",".join(nn)); bad["number"] += 1
    if d == "UPAR" and re.search(r"bhaav[^.]{0,40}(entry|zone)[^.]{0,30}neeche", txt, re.I): e.append("GALAT-disha"); bad["direction"] += 1
    if d == "NEECHE" and re.search(r"bhaav[^.]{0,40}(entry|zone)[^.]{0,30}upar", txt, re.I): e.append("GALAT-disha"); bad["direction"] += 1
    if any(x in up for x in ("WIT", "MIT", "QIT", "HIT", "YIT") if x != it["rule"]): e.append("galat-rule-naam"); bad["rule"] += 1
    out.append(("OK  " if not e else "BAD ") + it["sym"] + " " + t[8:] + "\n    -> " + txt + ("\n    !! " + ";".join(e) if e else ""))
os.makedirs(APP + "/ci-out", exist_ok=True); open("real_out.txt", "w").write("\n".join(out))
print("PUBLIC SUMMARY: cases", len(items), "errors", bad)   # sirf ginti
