import pandas as pd, numpy as np
d=pd.read_pickle("../data/raw/polymarket/path2.pkl")
spx=d[d.asset=="SPX"].copy(); spx["date"]=pd.to_datetime(spx["date"])
sh=pd.read_pickle("../data/raw/index/sh000001.pkl")["close"]
sh.index=pd.to_datetime(sh.index)
ret=sh.pct_change()*100
cal=sh.index
def next_session(dt):
    later=cal[cal>dt+pd.Timedelta(days=0)]
    later=later[later>=dt+pd.Timedelta(days=1)]
    return later[0] if len(later) else pd.NaT
spx["react"]=spx["date"].apply(next_session)
spx["sh_ret"]=spx["react"].map(ret)
x=spx.dropna(subset=["sh_ret","p_dec"]).copy()
x["strength"]=(x.p_dec-0.5).abs()
x["hit"]=((x.p_dec>0.5)==(x.sh_ret>0)).astype(float)
print(f"样本 n={len(x)}  上证次日上涨率={ (x.sh_ret>0).mean()*100:.1f}%")
print(f"全部样本：盘口方向命中={x.hit.mean()*100:.1f}%   corr(p_dec, 上证次日收益)={x.p_dec.corr(x.sh_ret):.3f}")
print()
for lo,lab in [(0,"全部"),(0.10,"|p-.5|>0.10"),(0.15,"|p-.5|>0.15"),(0.25,"|p-.5|>0.25")]:
    s=x[x.strength>lo]
    print(f"{lab:14s} n={len(s):3d} 命中={s.hit.mean()*100:5.1f}%  平均收益(按方向)={np.where(s.p_dec>0.5,s.sh_ret,-s.sh_ret).mean():+.3f}%")
print()
print("按 p_dec 分档：")
x["b"]=pd.cut(x.p_dec,[0,.3,.4,.5,.6,.7,1])
print(x.groupby("b",observed=True).agg(n=("sh_ret","size"),上证平均收益=("sh_ret","mean"),上涨率=("sh_ret",lambda s:(s>0).mean()*100)).round(3).to_string())
