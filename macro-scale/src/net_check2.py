import requests
H = {"User-Agent": "Mozilla/5.0"}
for u in ["https://query1.finance.yahoo.com/v8/finance/chart/AAPL?range=1d&interval=1d",
          "https://api.binance.com/api/v3/ping",
          "https://www.google.com"]:
    try:
        r = requests.get(u, headers=H, timeout=12)
        print("%-40s %s" % (u[:40], r.status_code))
    except Exception as e:
        print("%-40s FAIL %s" % (u[:40], type(e).__name__))