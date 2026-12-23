import pandas as pd, numpy as np
from pathlib import Path
PM=Path("../data/raw/polymarket")
ev=pd.read_pickle(PM/"SPX_events.pkl"); hist=pd.read_pickle(PM/"SPX_history.pkl")
amps=[]
for _,r in ev.iterrows():
    h=hist.get(r["tok_up"]) or []
    if len(h)<10: continue
    t=pd.to_datetime([x["t"] for x in h],unit="s",utc=True).tz_convert("Asia/Shanghai")
    s=pd.Series([x["p"] for x in h],index=t).sort_index()
    T=pd.Timestamp(r["end"]); cut=(T-pd.Timedelta(hours=9)).tz_convert("Asia/Shanghai")
    pre=s[s.index<=cut]
    if len(pre)<10: continue
    amps.append(pre.max()-pre.min())
a=pd.Series(amps)
print("样本", len(a))
print("振幅分布: 中位 %.3f  p75 %.3f  p90 %.3f  最大 %.3f" % (a.median(), a.quantile(.75), a.quantile(.90), a.max()))
cur=0.270
print("当前振幅 %.3f -> 历史分位 %.0f%%" % (cur, (a<cur).mean()*100))
