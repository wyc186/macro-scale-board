import requests, pandas as pd, sys, time
sys.stdout.reconfigure(encoding='utf-8')
p={"secid":"100.UDI","klt":"101","fqt":"1","lmt":"50000","end":"20500000","iscca":"1","fields1":"f1,f2,f3,f4,f5,f6,f7,f8","fields2":"f51,f52,f53,f54,f55,f56,f57,f58,f59,f60,f61,f62,f63,f64","ut":"f057cbcbce2a86e2866ab8877db1d059","forcect":"1"}
j=None
for i in range(4):
    try:
        r=requests.get("http://push2his.eastmoney.com/api/qt/stock/kline/get", params=p, timeout=30)
        print("status",r.status_code,len(r.content),r.text[:120])
        j=r.json(); break
    except Exception as e:
        print("retry",i,repr(e)[:100]); time.sleep(4)
if j is None: raise SystemExit(1)
df=pd.DataFrame([x.split(",") for x in j["data"]["klines"]])
s=pd.Series(pd.to_numeric(df[2]).values,index=pd.to_datetime(df[0])).sort_index()
c=pd.read_pickle("../data/cache/dxy.pkl")["dxy"]
cmp=pd.DataFrame({"new":s,"old":c}).dropna().tail(20)
print(cmp.to_string())
print("diffs>0.05:", (abs(cmp.new-cmp.old)>0.05).sum(), "of", len(cmp))
