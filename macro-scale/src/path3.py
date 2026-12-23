import pandas as pd, numpy as np
from pathlib import Path
PM=Path("../data/raw/polymarket")
rows=[]
for key in ["SPX","NDX","GOLD","BTC","ETH","SOL"]:
    ev=pd.read_pickle(PM/f"{key}_events.pkl"); hist=pd.read_pickle(PM/f"{key}_history.pkl")
    for _,r in ev.iterrows():
        h=hist.get(r["tok_up"]) or []
        if len(h)<6: continue
        t=pd.to_datetime([x["t"] for x in h],unit="s",utc=True).tz_convert("Asia/Shanghai")
        s=pd.Series([x["p"] for x in h],index=t).sort_index()
        T=pd.Timestamp(r["end"]); cut=(T-pd.Timedelta(hours=9)).tz_convert("Asia/Shanghai")
        pre=s[s.index<=cut]; post=s[(s.index>cut)&(s.index<T)]
        if len(pre)<4: continue
        dp=pre.diff().dropna()
        vol=float(pre.std()); rng=float(pre.max()-pre.min())
        eff=float(abs(pre.iloc[-1]-pre.iloc[0])/(dp.abs().sum()+1e-9))
        # 决策后路径（仅诊断，不可用于筛选）
        late=float(post.diff().dropna().abs().sum()) if len(post)>1 else 0.0
        tot=float(dp.abs().sum())+late
        rows.append({"asset":key,"date":T.tz_convert("America/New_York").date(),
                     "p_dec":float(pre.iloc[-1]),"p_vol_pre":vol,"range_pre":rng,
                     "eff_pre":eff,"n_pre":len(pre),
                     "post_move":late,"post_share":float(late/(tot+1e-9)),
                     "realized_up":1.0 if float(r["final"][0])>=0.5 else 0.0})
d=pd.DataFrame(rows); d.to_pickle(PM/"path2.pkl")
d["hit"]=((d.p_dec>0.5)==(d.realized_up==1)).astype(float)
d["strength"]=(d.p_dec-0.5).abs()
print("rows",len(d),"总命中",round(d.hit.mean()*100,1))
print()
print("== 决策前波动 p_vol_pre（全部样本）==")
d["vt"]=pd.qcut(d.p_vol_pre,4,labels=["Q1低","Q2","Q3","Q4高"])
print(d.groupby("vt",observed=True).agg(n=("hit","size"),命中=("hit",lambda x:round(x.mean()*100,1)),强度=("strength",lambda x:round(x.mean(),3))).to_string())
print()
print("== 仅在强信号内（|p-.5|>0.25）==")
s=d[d.strength>0.25].copy()
s["vt3"]=pd.qcut(s.p_vol_pre,3,labels=["低","中","高"])
print(s.groupby("vt3",observed=True).agg(n=("hit","size"),命中=("hit",lambda x:round(x.mean()*100,1)),强度=("strength",lambda x:round(x.mean(),3))).round(3).to_string())
print()
print("== 路径效率 eff_pre（决策前）==")
d["et"]=pd.qcut(d.eff_pre,3,labels=["来回","中","单边"])
print(d.groupby("et",observed=True).agg(n=("hit","size"),命中=("hit",lambda x:round(x.mean()*100,1)),强度=("strength",lambda x:round(x.mean(),3))).round(3).to_string())
