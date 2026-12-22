import json, time, http.cookiejar, urllib.request, datetime, re
UA = {"User-Agent": "Mozilla/5.0", "Accept": "application/json,text/plain,*/*", "Referer": "https://www.nseindia.com/"}
op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
def get(u, js=True):
    b = op.open(urllib.request.Request(u, headers=UA), timeout=30).read(); return json.loads(b) if js else b
d = lambda s: datetime.datetime.strptime(s, "%d-%b-%Y") if s else datetime.datetime(1900, 1, 1)
for s in ["TCS", "SBIN"]:
    fq = get(f"https://www.nseindia.com/api/corporates-financial-results?index=equities&symbol={s}&period=Quarterly")
    fq = sorted(fq, key=lambda x: d(x.get("toDate")), reverse=True)
    print(s, "finq latest:", [(x.get("toDate"), x.get("consolidated"), bool(x.get("xbrl"))) for x in fq[:4]])
    x = next((x for x in fq if x.get("xbrl") and x.get("consolidated") == "Consolidated"), fq[0]); time.sleep(1)
    try:
        b = get(x["xbrl"], js=False); t = b.decode("utf8", "ignore")
        tags = sorted(set(re.findall(r"<in-[a-z-]+:([A-Za-z]+)", t)))
        print(" finxbrl OK", len(b), "bytes, tags", len(tags), [g for g in tags if re.search(r"Revenue|ProfitLoss$|Borrow|Assets$|Liabilities$|CashFlow|OperatingActivities|EarningsPerShare", g)][:20])
    except Exception as e: print(" finxbrl FAIL", e)
    time.sleep(1)
    sh = get(f"https://www.nseindia.com/api/corporate-share-holdings-master?index=equities&symbol={s}")
    try:
        b = get(sh[0]["xbrl"], js=False); t = b.decode("utf8", "ignore")
        tags = sorted(set(re.findall(r"<in-[a-z-]+:([A-Za-z]+)", t)))
        print(" shpxbrl OK", len(b), "bytes, tags", len(tags), [g for g in tags if re.search(r"Institution|Foreign|Mutual|Promoter|Percentage", g)][:25])
        ctx = sorted(set(re.findall(r'contextRef="([^"]+)"', t)))[:40]; print(" ctx sample", ctx)
    except Exception as e: print(" shpxbrl FAIL", e)
    time.sleep(1)
