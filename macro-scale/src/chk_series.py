import sys, requests
try: sys.stdout.reconfigure(encoding="utf-8")
except: pass
H = {"User-Agent": "Mozilla/5.0", "Accept": "application/json"}
series = {"BTC": 41, "ETH": 40, "SOL": 10086, "SPX": 10383, "GOLD": 11307}
for name, sid in series.items():
    r = requests.get("https://gamma-api.polymarket.com/events",
                     params={"series_id": sid, "limit": 5, "closed": "false"}, headers=H, timeout=25)
    d = r.json()
    print("%-5s 未关闭 %d" % (name, len(d)))
    for e in (d if isinstance(d, list) else [])[:3]:
        print("     ", e.get("title"), "->", e.get("endDate"))