import sys, requests
try: sys.stdout.reconfigure(encoding="utf-8")
except: pass
H = {"User-Agent": "Mozilla/5.0", "Accept": "application/json"}
for params in [{"series_id": 10383, "limit": 6, "closed": "false"},
               {"series_id": 10383, "limit": 6},
               {"tag_slug": "stocks", "limit": 8, "closed": "false"}]:
    try:
        r = requests.get("https://gamma-api.polymarket.com/events", params=params, headers=H, timeout=25)
        d = r.json()
        print("params", params, "->", len(d))
        for e in (d if isinstance(d, list) else [])[:6]:
            print("   ", e.get("title"), "| end", e.get("endDate"), "| closed", e.get("closed"))
    except Exception as ex:
        print("ERR", params, str(ex)[:80])