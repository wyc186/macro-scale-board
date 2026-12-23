import requests, time
H = {"User-Agent": "Mozilla/5.0"}
targets = ["https://gamma-api.polymarket.com/events?limit=1",
           "https://clob.polymarket.com/",
           "https://api.hyperliquid.xyz/info",
           "https://www.baidu.com"]
for u in targets:
    try:
        r = requests.get(u, headers=H, timeout=15)
        print("%-55s %s  %d bytes" % (u, r.status_code, len(r.content)))
    except Exception as e:
        print("%-55s FAIL %s" % (u, str(e)[:60]))