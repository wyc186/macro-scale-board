import requests, json, pandas as pd, numpy as np
H={"User-Agent":"Mozilla/5.0","Accept":"application/json"}
def get(u,**kw): return requests.get(u,headers=H,timeout=25,**kw)
r=get("https://gamma-api.polymarket.com/public-search",params={"q":"S&P 500 (SPX) Up or Down on December 9","limit":5})
evs=r.json().get("events",[])
e=[x for x in evs if "December 9" in (x.get("title") or "") and pd.Timestamp(x["endDate"]).year==2026][0]
m=e["markets"][0]
tok=json.loads(m["clobTokenIds"])[0]
print("event:",e["title"],"| resolve",e["endDate"])
print("price:",m["outcomePrices"],"| vol24:",m.get("volume24hr"),"| liq:",m.get("liquidity"),"| spread:",m.get("spread"))
st=int(pd.Timestamp(m["startDate"]).timestamp()); en=int(pd.Timestamp(m["endDate"]).timestamp())
h=get("https://clob.polymarket.com/prices-history",params={"market":tok,"startTs":st,"endTs":en,"fidelity":1}).json()["history"]
t=pd.to_datetime([x["t"] for x in h],unit="s",utc=True).tz_convert("Asia/Shanghai")
s=pd.Series([x["p"] for x in h],index=t).sort_index()
print("path obs:",len(s),"from",s.index[0],"to",s.index[-1])
print("first %.3f  now %.3f  min %.3f  max %.3f  mean %.3f  vol %.4f"%(
  s.iloc[0],s.iloc[-1],s.min(),s.max(),s.mean(),s.std()))
print("1h chg %.3f  3h chg %.3f  6h chg %.3f"%(s.iloc[-1]-s.iloc[-61] if len(s)>61 else 0,
  s.iloc[-1]-s.iloc[-181] if len(s)>181 else 0, s.iloc[-1]-s.iloc[-361] if len(s)>361 else 0))
# 最近 3 小时轨迹（每 20 分钟）
print()
print("最近轨迹（每20分钟）：")
idx=range(max(0,len(s)-181),len(s),20)
for i in idx:
    print("  ",s.index[i].strftime("%m-%d %H:%M"),"%.3f"%s.iloc[i])
