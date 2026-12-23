import requests
H={"User-Agent":"Mozilla/5.0"}
for name,u in [("binance","https://api.binance.com/api/v3/klines?symbol=BTCUSDT&interval=1d&limit=3"),
               ("coingecko","https://api.coingecko.com/api/v3/ping"),
               ("stooq_gold","https://stooq.com/q/d/l/?s=xauusd&i=d"),
               ("yahoo","https://query1.finance.yahoo.com/v8/finance/chart/GC=F?range=5d&interval=1d")]:
    try:
        r=requests.get(u,headers=H,timeout=12)
        print(name, r.status_code, len(r.content), r.text[:100].replace(chr(10)," "))
    except Exception as e:
        print(name,"ERR",type(e).__name__,str(e)[:70])
