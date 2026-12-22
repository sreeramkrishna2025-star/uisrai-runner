import json, time, http.cookiejar, urllib.request
UA = {"User-Agent": "Mozilla/5.0", "Accept": "application/json,text/plain,*/*", "Referer": "https://www.nseindia.com/"}
op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
def get(u): return json.loads(op.open(urllib.request.Request(u, headers=UA), timeout=30).read())
for s in ["TCS", "SBIN"]:
    j = get(f"https://www.nseindia.com/api/results-comparision?symbol={s}")
    rc = j["resCmpData"]; print(s, "rescmp n", len(rc), "periods:", [ (x.get("re_from_dt"), x.get("re_to_dt"), x.get("re_res_type"), x.get("re_create_dt")) for x in rc])
    print("FULL0:", json.dumps({k: v for k, v in rc[0].items() if v not in (None, "", "-")})[:1800])
    time.sleep(1)
    sh = get(f"https://www.nseindia.com/api/corporate-share-holdings-master?index=equities&symbol={s}")
    print("shp dates:", [x.get("date") for x in sh[:6]], "keys:", sorted(sh[0].keys()))
    time.sleep(1)
    fq = get(f"https://www.nseindia.com/api/corporates-financial-results?index=equities&symbol={s}&period=Quarterly")
    fq = sorted(fq, key=lambda x: x.get("toDate") or "", reverse=True)
    print("finq top:", json.dumps({k: fq[0].get(k) for k in ("toDate", "consolidated", "xbrl", "resultDetailedDataLink", "relatingTo", "filingDate")})[:600])
    time.sleep(1)
