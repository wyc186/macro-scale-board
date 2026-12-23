import pandas as pd, numpy as np
p=pd.read_pickle("../data/raw/polymarket/path2.pkl"); p["date"]=pd.to_datetime(p["date"])
sh=pd.read_pickle("../data/raw/index/sh000001.pkl")["close"]; sh.index=pd.to_datetime(sh.index)
ret=sh.pct_change()*100; cal=sh.index
def nxt(dt):
    l=cal[cal>=dt+pd.Timedelta(days=1)]
    return l[0] if len(l) else pd.NaT
shret=pd.Series({d:ret.get(nxt(d),np.nan) for d in sorted(p["date"].unique())})
# 加密合成：三票打分均值
c=p[p.asset.isin(["BTC","ETH","SOL"])].pivot_table(index="date",columns="asset",values="p_dec")
c["crypto"]=c.mean(axis=1)
d=c[["crypto"]].copy(); d["shret"]=d.index.map(shret); d=d.dropna()
print("加密合成 n=",len(d)," corr(crypto_score, 上证次日)=",round(d.crypto.corr(d.shret),3))
d["dir"]=np.where(d.crypto>0.5,1,-1)
d["hit"]=(np.sign(d.shret)==d.dir)
print("方向命中:",round(d.hit.mean()*100,1),"%  上涨基准:",round((d.shret>0).mean()*100,1),"%")
d["str"]= (d.crypto-0.5).abs()
for lo in [0,0.05,0.10,0.20]:
    s=d[d.str>lo]
    if len(s): print(f"  强度>{lo:.2f}: n={len(s):3d} 命中={s.hit.mean()*100:.1f}% 方向收益={np.where(s.dir==1,s.shret,-s.shret).mean():+.3f}%")
print()
for a in ["BTC","GOLD","SPX"]:
    x=p[p.asset==a].set_index("date")["p_dec"]; x=x.reindex(d.index).dropna()
    y=d.shret.reindex(x.index)
    print(f"{a:5s} corr(p, 上证次日)={x.corr(y):.3f}  方向命中={((np.sign(y)==np.where(x>0.5,1,-1)).mean()*100):.1f}%")
