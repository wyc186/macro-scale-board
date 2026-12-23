import pandas as pd, numpy as np, requests
d=pd.read_pickle("../data/raw/polymarket/path2.pkl")
spx=d[d.asset=="SPX"].copy(); spx["date"]=pd.to_datetime(spx["date"])
sh=pd.read_pickle("../data/raw/index/sh000001.pkl")["close"]; sh.index=pd.to_datetime(sh.index)
ret=sh.pct_change()*100; cal=sh.index
def nxt(dt):
    l=cal[cal>=dt+pd.Timedelta(days=1)]
    return l[0] if len(l) else pd.NaT
spx["react"]=spx["date"].apply(nxt); spx["shret"]=spx["react"].map(ret)
x=spx.dropna(subset=["shret"])
print("p_vol_pre vs |上证次日收益| corr =", round(x.p_vol_pre.corr(x.shret.abs()),3), " n=",len(x))
x["vq"]=pd.qcut(x.p_vol_pre,3,labels=["低","中","高"])
print(x.groupby("vq",observed=True)["shret"].apply(lambda s: round(s.abs().mean(),3)).to_string())
print()
H={"User-Agent":"Mozilla/5.0","Accept":"application/json"}
for q in ["Fed decision in December","Fed decision in January","CPI","recession in 2027"]:
    r=requests.get("https://gamma-api.polymarket.com/public-search",params={"q":q,"limit":5},headers=H,timeout=25)
    for e in r.json().get("events",[])[:4]:
        s=(e.get("series") or [{}])[0]
        print(f"{q:28s} | {e.get('title')[:52]:52s} | series={s.get('id')} {s.get('slug')} | v24={e.get('volume24hr')}")
