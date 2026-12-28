import requests, pandas as pd, sys, datetime
sys.stdout.reconfigure(encoding='utf-8')
H={"User-Agent":"Mozilla/5.0"}
u="https://query1.finance.yahoo.com/v8/finance/chart/DX-Y.NYB?range=1y&interval=1d"
r=requests.get(u,headers=H,timeout=30); print(r.status_code,len(r.content)); j=r.json()
res=j["chart"]["result"][0]; ts=res["timestamp"]; cl=res["indicators"]["quote"][0]["close"]
s=pd.Series(cl,index=pd.to_datetime(ts,unit='s').tz_localize('UTC').tz_convert('America/New_York').normalize().tz_localize(None)).dropna()
print(s.tail(8)); print(len(s), s.index.min().date())
c=pd.read_pickle("../data/cache/dxy.pkl")["dxy"]
cmp=pd.DataFrame({"y":s,"old":c}).dropna().tail(10); print(cmp.to_string())