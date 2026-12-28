import requests, pandas as pd, sys
sys.stdout.reconfigure(encoding='utf-8')
p={"secid":"100.UDI","klt":"101","fqt":"1","lmt":"50000","end":"20500000","iscca":"1",
"fields1":"f1,f2,f3,f4,f5,f6,f7,f8","fields2":"f51,f52,f53,f54,f55,f56,f57,f58,f59,f60,f61,f62,f63,f64","ut":"f057cbcbce2a86e2866ab8877db1d059","forcect":"1"}
r=requests.get("http://push2his.eastmoney.com/api/qt/stock/kline/get", params=p, timeout=30)
j=r.json(); kl=j["data"]["klines"]; print(j["data"].get("name"), len(kl)); print(kl[-3:]); print(kl[0])
df=pd.DataFrame([x.split(",") for x in kl]); s=pd.Series(pd.to_numeric(df[2]).values,index=pd.to_datetime(df[0])).sort_index()
print(s.tail(4)); print("12-18 compare:"); print(s.loc["2026-12-18"] if "2026-12-18" in s.index.astype(str).values else "n/a")
print(pd.read_pickle("../data/cache/dxy.pkl").tail(3))
