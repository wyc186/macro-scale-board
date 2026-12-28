import requests, sys, json
sys.stdout.reconfigure(encoding='utf-8')
H={"User-Agent":"Mozilla/5.0"}
urls=["https://query1.finance.yahoo.com/v8/finance/chart/DX-Y.NYB?range=5y&interval=1d",
      "https://hq.sinajs.cn/list=DINIW",
      "http://push2his.eastmoney.com/api/qt/stock/kline/get?secid=100.UDI&klt=101&fqt=1&lmt=5&end=20500000&fields1=f1&fields2=f51,f53"]
for u in urls:
    try:
        r=requests.get(u,headers={**H,"Referer":"https://finance.sina.com.cn/"},timeout=20)
        print(u[:80], r.status_code, len(r.content), r.text[:200].replace('\n',' ')[:200])
    except Exception as e: print(u[:80], 'ERR', repr(e)[:200])
