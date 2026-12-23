import sys, requests
try: sys.stdout.reconfigure(encoding="utf-8")
except: pass
H = {"User-Agent": "Mozilla/5.0", "Accept": "application/json"}
for q in ["S&P 500", "SPX", "Nasdaq", "Gold", "Bitcoin Up or Down"]:
    try:
        r = requests.get("https://gamma-api.polymarket.com/public-search", params={"q": q, "limit": 20}, headers=H, timeout=25)
        evs = [e for e in r.json().get("events", []) if not e.get("closed")]
        print("%-16s 未关闭 %d 个" % (q, len(evs)))
        for e in evs[:3]:
            print("    ", e.get("title"), "->", e.get("endDate"))
    except Exception as ex:
        print(q, "ERR", str(ex)[:60])