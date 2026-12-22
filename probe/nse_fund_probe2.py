import json, time, http.cookiejar, urllib.request, re
UA = {"User-Agent": "Mozilla/5.0", "Accept": "application/json,text/plain,*/*", "Referer": "https://www.nseindia.com/"}
op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
def get(u, js=True):
    b = op.open(urllib.request.Request(u, headers=UA), timeout=40).read(); return json.loads(b) if js else b
for s in ["TCS", "SBIN"]:
    for u in [f"https://www.nseindia.com/api/integrated-filing-results?index=equities&symbol={s}&type=Integrated%20Filing-%20Financials",
              f"https://www.nseindia.com/api/integrated-filing-results?symbol={s}",
              f"https://www.nseindia.com/api/integrated-filing-results?index=equities&symbol={s}&page=1&size=20"]:
        try:
            j = get(u); d = j.get("data", j) if isinstance(j, dict) else j
            print(s, "OK", u.split("?")[1][:60], "n", len(d) if isinstance(d, list) else "-", json.dumps(d[0] if isinstance(d, list) and d else j)[:900])
            if isinstance(d, list) and d:
                x = d[0]; link = next((v for k, v in x.items() if isinstance(v, str) and v.endswith(".xml")), None)
                print("  xml link:", link)
                if link:
                    t = get(link, js=False).decode("utf8", "ignore"); tags = sorted(set(re.findall(r"<in-[a-z-]+:([A-Za-z]+)", t)))
                    print("  xml OK tags", len(tags), [g for g in tags if re.search(r"^RevenueFromOperations$|^ProfitLoss$|Borrowings|^Assets$|^Liabilities$|^EquityAndLiabilities$|OperatingActivities|BasicEarningsPerShare|^Income$", g)])
                break
        except Exception as e:
            print(s, "FAIL", u.split("?")[1][:60], e)
        time.sleep(1.2)
