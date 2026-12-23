# NAKLI data. Model ko poora rulebook "baby ki tarah" sikhaya (prompt me): rule + sahi udaharan. Python faisla aur tulna (upar/neeche) pehle nikalta hai,
# model sirf 2-3 vakya Hinglish me wajah likhta hai. Check: verdict badla? naya number? galat disha (upar/neeche)? galat timeframe?
import sys, json, re, time, random
from llama_cpp import Llama
RB = """Tum ek chhote bachche ke teacher ho jo apne maalik (swing trader) ko ek stock ka haal aasaan Hinglish (Roman Hindi) me samjhate ho.
Tum KHUD kuch tay nahi karte. FAISLA aur sab tulna (upar/neeche) pehle se likhi mili hain. Tum sirf unhe 2-3 chhote vakya me samjhao.

HAMARA RULEBOOK (bachche ki tarah):
1. Hum sirf BUY karte hain, sirf Demand zone (jahan se bhaav pehle tezi se upar gaya) me.
2. Paanch rule hain, chhote se bade frame: WIT (Weekly zone), MIT (Monthly zone), QIT (Quarterly zone), HIT (Half-yearly zone), YIT (Yearly zone).
3. ZONE kya hai: legin (shuruaat ki candle) + base (1-3 chhoti candle) + legout (badi taakatwar candle jo upar le gayi). Zone ki upar wali line = PROXIMAL (entry), neeche wali = DISTAL (stop-loss ke paas). Zone FRESH ho (pehle toota/test na hua ho); 3 touch ke baad bekaar.
3b. Har rule me: bada zone = LOCATION (kahan ladai jeeti), uske andar chhota zone = ENTRY zone (kahan order lagana). Entry zone ki upar wali line = entry bhaav.
4. TREND = GTF indicator (50 SMA wali ghadi) ka trend, Up / Sideways / Down. Rule ke hisaab se ek frame ka GTF dekhte hain (WIT: Daily, MIT: Weekly, QIT: Monthly, HIT: Quarterly, YIT: Half-yearly). Wo Down ho to trade nahi (BACHHO). Sideways ka niyam: sirf WIT me Sideways nahi chalta (WIT me sirf Up). MIT, QIT, HIT, YIT me Up aur Sideways DONO chalte hain, wahan Sideways koi kami nahi.
5. Bhaav entry ke paas (2% ke andar) ho to SETUP BANA. Bhaav entry se door upar ho to INTEZAAR (bhaav girke entry par aaye tab). Bhaav zone ke neeche tut gaya to BACHHO.
6. Stop-loss = entry se 2 ATR neeche. Target = entry se 4 ATR upar. 
7. KAMZOR POINT: result kamzor, karz zyada, FII/DII bech rahe, P/E mehnga, promoter ghata. 3-4 kamzor point = INTEZAAR. 5 ya zyada = BACHHO.
8. Hum order nahi lagate. Ye sirf jaankari hai. Koi salah nahi.

NIYAM TUMHARE LIYE: faisla (SETUP BANA / INTEZAAR / BACHHO) badalna nahi. Faisla ka shabd wajah me ek baar likho. Doosre faislon ke shabd (SETUP BANA / INTEZAAR / BACHHO me se baaki do) wajah me bilkul mat likho, "nahi" ke saath bhi nahi. Wajah me sirf apne rule ka naam likho, doosre rule ka naam mat likho. Sirf wahi numbers likho jo "tathya" me diye hain. Upar/neeche wahi likho jo "tathya" me likha hai. Naya number ya naya rule mat banao."""
EX = [
 ("tathya: rule=WIT, GTF Daily=Up, bhaav entry se 0.8% UPAR, entry 250.0, SL 238.0, target 274.0, kamzor point 0. faisla=SETUP BANA", "SETUP BANA: bhaav entry 250.0 ke bilkul paas (0.8% upar) hai aur GTF Up hai. SL 238.0 aur target 274.0 rakho, koi kamzor point nahi."),
 ("tathya: rule=MIT, GTF Weekly=Up, bhaav entry se 9.5% UPAR, entry 100.0, SL 92.0, target 116.0, kamzor point 1. faisla=INTEZAAR", "INTEZAAR: bhaav entry 100.0 se 9.5% upar hai, abhi door hai. Bhaav girke entry par aaye tab dekhna."),
 ("tathya: rule=MIT, GTF Weekly=Sideways, bhaav entry se 1.2% UPAR, entry 400.0, SL 380.0, target 440.0, kamzor point 1. faisla=SETUP BANA", "SETUP BANA: bhaav entry 400.0 ke paas (1.2% upar) hai. MIT me GTF Sideways bhi chalta hai. SL 380.0 aur target 440.0, ek kamzor point dhyan me rakho."),
 ("tathya: rule=QIT, GTF Monthly=Down, bhaav entry se 0.0% barabar, entry 80.0, SL 74.0, target 92.0, kamzor point 2. faisla=BACHHO", "BACHHO: GTF trend Down hai, isliye rule me trade nahi banta. Entry 80.0 par bhaav hai par trend saath nahi."),
]
def mk(i, r):
    rule = r.choice(["WIT", "MIT", "QIT", "HIT", "YIT"]); trend = r.choice(["Up", "Up", "Sideways", "Down"])
    entry = round(r.uniform(50, 900), 1); atr = round(entry * r.uniform(0.01, 0.03), 1)
    gap = round(r.choice([r.uniform(-8, -0.2), r.uniform(-0.5, 2), r.uniform(2.5, 14)]), 1); price = round(entry * (1 + gap / 100), 1)
    flags = r.choice([0, 0, 1, 2, 3, 4, 5, 6]); zb = round(entry - 2.2 * atr, 1)
    sl, tg = round(entry - 2 * atr, 1), round(entry + 4 * atr, 1)
    if trend == "Down" or (rule == "WIT" and trend == "Sideways") or price < zb or flags >= 5: v = "BACHHO"
    elif gap > 2 or flags >= 3: v = "INTEZAAR"
    else: v = "SETUP BANA"
    d = "UPAR" if gap > 0.05 else ("NEECHE" if gap < -0.05 else "barabar")
    gf = {"WIT": "Daily", "MIT": "Weekly", "QIT": "Monthly", "HIT": "Quarterly", "YIT": "Half-yearly"}[rule]
    t = f"tathya: rule={rule}, GTF {gf}={trend}, bhaav entry se {abs(gap)}% {d}, entry {entry}, SL {sl}, target {tg}, kamzor point {flags}. faisla={v}"
    return dict(t=t, v=v, d=d, nums={str(x).rstrip('0').rstrip('.') for x in (abs(gap), entry, sl, tg, flags, 2, 3, 4, 5)}, rule=rule)
r = random.Random(7); CASES = [mk(i, r) for i in range(40)]
for path in sys.argv[1:]:
    llm = Llama(model_path=path, n_ctx=4096, n_threads=4, verbose=False); print("==", path); NOTHINK = any(k in path.lower() for k in ("qwen3.5", "qwen3.6")); t0 = time.time(); bad = dict(verdict=0, number=0, direction=0, rule=0)
    for c in CASES:
        msgs = [{"role": "system", "content": RB}]
        for u, a in EX: msgs += [{"role": "user", "content": u}, {"role": "assistant", "content": a}]
        msgs.append({"role": "user", "content": c["t"] + (" /no_think" if "qwen3" in path.lower() else "")})
        if NOTHINK:  # Qwen3.5/3.6: /no_think nahi maante; khali think block pehle se de do
            pr = "".join("<|im_start|>%s\n%s<|im_end|>\n" % (m["role"], m["content"].replace(" /no_think", "")) for m in msgs) + "<|im_start|>assistant\n<think>\n\n</think>\n\n"
            raw = llm.create_completion(pr, max_tokens=120, temperature=0.1, stop=["<|im_end|>"])["choices"][0]["text"]
        else:
            raw = llm.create_chat_completion(messages=msgs, max_tokens=120, temperature=0.1)["choices"][0]["message"]["content"]
        txt = re.sub(r"<think>.*?</think>", "", raw, flags=re.S).strip().replace("\n", " ")
        up = txt.upper()
        e = []
        if c["v"] not in up: e.append("verdict-shabd-nahi"); bad["verdict"] += 1
        if any(w in up for w in ("SETUP BANA", "INTEZAAR", "BACHHO") if w != c["v"]): e.append("DOOSRA-verdict"); bad["verdict"] += 1
        nn = sorted(n for n in set(re.findall(r"\d+(?:\.\d+)?", txt)) if n.rstrip("0").rstrip(".") not in c["nums"])
        if nn: e.append("naya-number:" + ",".join(nn)); bad["number"] += 1
        if c["d"] == "UPAR" and re.search(r"bhaav[^.]{0,40}(entry|zone)[^.]{0,30}neeche", txt, re.I): e.append("GALAT-disha"); bad["direction"] += 1
        if c["d"] == "NEECHE" and re.search(r"bhaav[^.]{0,40}(entry|zone)[^.]{0,30}upar", txt, re.I): e.append("GALAT-disha"); bad["direction"] += 1
        others = [x for x in ("WIT", "MIT", "QIT", "HIT", "YIT") if x != c["rule"]]
        if any(x in up for x in others): e.append("galat-rule-naam"); bad["rule"] += 1
        print(("OK  " if not e else "BAD ") + c["v"] + " | " + c["t"][8:90] + " ||| " + txt[:230] + (" ||| " + ";".join(e) if e else ""))
    print("SUMMARY", path.split("/")[-1], "cases", len(CASES), "errors", bad, "seconds", int(time.time() - t0))
