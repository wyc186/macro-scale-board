import pandas as pd, numpy as np
d=pd.read_pickle("../data/raw/polymarket/path2.pkl")
spx=d[d.asset=="SPX"].copy(); spx["date"]=pd.to_datetime(spx["date"])
px=pd.read_pickle("../data/raw/index/US_INX.pkl")["close"]; px.index=pd.to_datetime(px.index)
ret=(px.pct_change()*100); ret.index=ret.index.date
spx["ret"]=spx["date"].map(ret); spx=spx.dropna(subset=["ret"])
b=spx[(spx.p_dec>=0.30)&(spx.p_dec<0.40)]
print(f"SPX 历史 p∈[0.30,0.40)：n={len(b)}")
print(f"  上涨率 {100*(b.realized_up==1).mean():.1f}%  平均收益 {b.ret.mean():+.3f}%  中位 {b.ret.median():+.3f}%")
print(f"  负收益时平均 {b[b.ret<0].ret.mean():.3f}%   正收益时平均 {b[b.ret>0].ret.mean():+.3f}%")
print(f"  平均振幅 |ret| {b.ret.abs().mean():.3f}%")
print()
print("当前盘口 p=0.365，今日累计漂移 -16pp")
drift=(spx.p_dec-spx.p_first)
s=spx[drift<-0.10]
print(f"历史漂移<-10pp: n={len(s)} 上涨率 {100*(s.realized_up==1).mean():.1f}% 平均收益 {s.ret.mean():+.3f}%")
