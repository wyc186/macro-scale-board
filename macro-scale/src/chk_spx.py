import sys, json, requests
try: sys.stdout.reconfigure(encoding="utf-8")
except: pass
H = {"User-Agent": "Mozilla/5.0", "Accept": "application/json"}
r = requests.get("https://gamma-api.polymarket.com/public-search",
                 params={"q": "S&P 500 Up or Down", "limit": 20}, headers=H, timeout=25)
evs = r.json().get("events", [])
print("events:", len(evs))
for e in evs[:8]:
    print(" -", e.get("title"), "|", e.get("startDate"), "->", e.get("endDate"), "| closed:", e.get("closed"))