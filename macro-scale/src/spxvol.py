import requests, pandas as pd, numpy as np, json
H={"User-Agent":"Mozilla/5.0","Accept":"application/json"}
def get(u,**kw): return requests.get(u,headers=H,timeout=25,**kw)
r=get("https://gamma-api.polymarket.com/public-search",params={"q":"S&P 500 (SPX) Up or Down","limit":10})
evs=[e for e in r.json().get("events",[]) if "December 9" in (e.get("title") or "")]
e=evs[0]; m=e["markets"][0]
tok=json.loads(m["clobTokenIds"])[0]
p_now=float(json.loads(m["outcomePrices"])[0])
st=int(pd.Timestamp(m["startDate"]).timestamp()); en=int(pd.Timestamp(m["endDate"]).timestamp())
h=get("https://clob.polymarket.com/prices-history",params={"market":tok,"startTs":st,"endTs":en,"fidelity":1}).json()["history"]
t=pd.to_datetime([x["t"] for x in h],unit="s",utc=True).tz_convert("Asia/Shanghai")
s=pd.Series([x["p"] for x in h],index=t).sort_index()
print("现在 p=", p_now, " 点数=", len(s))
print("开盘 %.3f 最低 %.3f 最高 %.3f 均值 %.3f" % (s.iloc[0], s.min(), s.max(), s.mean()))
print("振幅 %.3f  标准差 %.4f" % (s.max()-s.min(), s.std()))
for mins in [30,60,120,180]:
    if len(s)>mins:
        print("  近%3d分钟变化 %+.3f  该段波动 %.4f" % (mins, s.iloc[-1]-s.iloc[-mins], s.iloc[-mins:].std()))
d=pd.read_pickle("../data/raw/polymarket/path2.pkl")
spx=d[d.asset=="SPX"]["p_vol_pre"].dropna()
cur=s.std()
print("")
print("历史决策前波动: 中位 %.3f  p75 %.3f  p90 %.3f" % (spx.median(), spx.quantile(.75), spx.quantile(.90)))
print("当前全天波动 %.4f -> 历史分位 %.0f%%" % (cur, (spx<cur).mean()*100))
