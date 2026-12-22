# 22 Dec 2026 probe: NSE ki public APIs se fundamentals ke kaunse fields milte hain (Upstox ki jagah). Sirf public company data.
import json, time, http.cookiejar, urllib.request, sys
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36",
      "Accept": "application/json,text/plain,*/*", "Accept-Language": "en-US,en;q=0.9", "Referer": "https://www.nseindia.com/"}
cj = http.cookiejar.CookieJar(); op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
def get(u, js=True):
    r = op.open(urllib.request.Request(u, headers=UA), timeout=30); b = r.read()
    return json.loads(b) if js else b
get("https://www.nseindia.com/", js=False); time.sleep(1)
def keys(x, d=0):
    if isinstance(x, dict): return {k: (keys(v, d+1) if d < 1 else type(v).__name__) for k, v in list(x.items())[:40]}
    if isinstance(x, list): return [f"list[{len(x)}]", keys(x[0], d) if x else None]
    return repr(x)[:60]
EP = {
 "quote": "https://www.nseindia.com/api/quote-equity?symbol={s}",
 "quote_trade": "https://www.nseindia.com/api/quote-equity?symbol={s}&section=trade_info",
 "results_cmp": "https://www.nseindia.com/api/results-comparision?symbol={s}",
 "fin_results_q": "https://www.nseindia.com/api/corporates-financial-results?index=equities&symbol={s}&period=Quarterly",
 "fin_results_a": "https://www.nseindia.com/api/corporates-financial-results?index=equities&symbol={s}&period=Annual",
 "shp_master": "https://www.nseindia.com/api/corporate-share-holdings-master?index=equities&symbol={s}",
}
for s in sys.argv[1:] or ["TCS", "SBIN", "360ONE"]:
    print("=" * 20, s)
    for k, u in EP.items():
        try:
            j = get(u.format(s=s)); print(f"[{k}] OK", json.dumps(keys(j))[:900])
        except Exception as e:
            print(f"[{k}] FAIL {type(e).__name__} {str(e)[:80]}")
        time.sleep(1.2)
# ek sample poora: results comparison aur shareholding master ka pehla item
try:
    j = get(EP["results_cmp"].format(s="TCS")); rc = j.get("resCmpData") if isinstance(j, dict) else j
    print("RESCMP sample:", json.dumps(rc[0] if isinstance(rc, list) else j)[:1500])
except Exception as e: print("rescmp sample fail", e)
try:
    j = get(EP["shp_master"].format(s="TCS")); print("SHP sample:", json.dumps(j[0] if isinstance(j, list) else j)[:800])
except Exception as e: print("shp sample fail", e)
try:
    j = get(EP["quote"].format(s="TCS")); m = j.get("metadata", {}); print("PE:", m.get("pdSymbolPe"), "sectorPE:", m.get("pdSectorPe"), "industry:", (j.get("industryInfo") or {}))
except Exception as e: print("quote fail", e)
