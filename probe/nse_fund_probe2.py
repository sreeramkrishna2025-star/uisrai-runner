import json, time, http.cookiejar, urllib.request, re
UA = {"User-Agent": "Mozilla/5.0", "Accept": "application/json,text/plain,*/*", "Referer": "https://www.nseindia.com/"}
op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
def get(u, js=True):
    b = op.open(urllib.request.Request(u, headers=UA), timeout=40).read(); return json.loads(b) if js else b.decode("utf8", "ignore")
def ctxs(t):
    out = {}
    for m in re.finditer(r'<xbrli:context id="([^"]+)">(.*?)</xbrli:context>', t, re.S):
        body = m.group(2); dims = re.findall(r'dimension="[^"]*:([^"]+)">[^:<]*:?([^<]+)<', body)
        per = re.findall(r"<xbrli:(startDate|endDate|instant)>([^<]+)<", body)
        out[m.group(1)] = (per, dims)
    return out
def facts(t, names):
    r = []
    for n in names:
        for m in re.finditer(r'<in-[a-z-]+:%s [^>]*contextRef="([^"]+)"[^>]*>([^<]*)<' % n, t):
            r.append((n, m.group(1), m.group(2)[:20]))
    return r
for s in ["TCS", "SBIN"]:
    j = get(f"https://www.nseindia.com/api/integrated-filing-results?index=equities&symbol={s}&type=Integrated%20Filing-%20Financials")
    d = j["data"]; print(s, "filings:", [(x["qe_Date"], x["consolidated"][:4], x["type_Sub"]) for x in d][:14])
    t = get(d[0]["xbrl"], js=False); C = ctxs(t)
    F = facts(t, ["RevenueFromOperations", "ProfitLoss", "Assets", "Liabilities", "EquityAndLiabilities", "CashFlowsFromUsedInOperatingActivities", "BasicEarningsPerShareFromContinuingAndDiscontinuedOperations", "BasicEarningsPerShareAfterExtraordinaryItems", "Borrowings", "BorrowingsCurrent", "BorrowingsNoncurrent", "PaidUpValueOfEquityShareCapital", "Income", "DateOfStartOfReportingPeriod", "DateOfEndOfReportingPeriod", "NatureOfReportStandaloneConsolidated"])
    used = sorted(set(c for _, c, _ in F))
    print(" contexts used:", {c: C.get(c) for c in used})
    print(" facts:", F[:40])
    time.sleep(1)
    sh = get(f"https://www.nseindia.com/api/corporate-share-holdings-master?index=equities&symbol={s}")
    t = get(sh[0]["xbrl"], js=False)
    F = facts(t, ["ShareholdingAsAPercentageOfTotalNumberOfShares"])
    keep = [f for f in F if not re.search(r"_Context\d", f[1]) or f[1].startswith("D_")][:60]
    print(" SHP %:", [(c, v) for _, c, v in F if re.search(r"ContextI$|^Main", c)][:60])
    time.sleep(1)
