import sys, time, requests
try: sys.stdout.reconfigure(encoding="utf-8")
except: pass
H = {"User-Agent": "Mozilla/5.0", "Accept": "application/json"}
def get(sid, tries=4):
    for i in range(tries):
        try:
            r = requests.get("https://gamma-api.polymarket.com/events",
                             params={"series_id": sid, "limit": 6, "closed": "false"},
                             headers=H, timeout=30)
            return r.json()
        except Exception as e:
            print("   retry %d: %s" % (i + 1, str(e)[:60]))
            time.sleep(2)
    return None
for name, sid in [("BTC", 41), ("GOLD", 11307), ("SPX", 10383)]:
    d = get(sid)
    if d is None:
        print(name, "全部重试失败")
        continue
    print("%-5s 未关闭 %d" % (name, len(d)))
    for e in d[:3]:
        print("     ", e.get("title"), "->", e.get("endDate"))