import pandas as pd, numpy as np, json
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
        T=pd.Timestamp(r["end"])
        # 只取结算前的点（排除结算后的0/1）
        s=s[s.index<T]
        if len(s)<5: continue
        d=s.diff().dropna()
        span=(s.index[-1]-s.index[0]).total_seconds()/3600 or 1
        p_dec=float(s.iloc[s.index.get_indexer([(T-pd.Timedelta(hours=9)).tz_convert("Asia/Shanghai")],method="nearest")[0]])
        late=d.iloc[-2:].abs().sum(); tot=d.abs().sum()
        rows.append({"asset":key,"date":T.tz_convert("America/New_York").date(),
                     "p_first":float(s.iloc[0]),"p_end":float(s.iloc[-1]),"p_dec":p_dec,
                     "p_vol":float(s.std()),"p_range":float(s.max()-s.min()),
                     "eff":float(abs(s.iloc[-1]-s.iloc[0])/(d.abs().sum()+1e-9)),
                     "late_share":float(late/(tot+1e-9)),
                     "n":len(s),"hours":span,
                     "realized_up":1.0 if float(r["final"][0])>=0.5 else 0.0})
d=pd.DataFrame(rows)
d.to_pickle(PM/"path.pkl")
print("rows",len(d))
print(d.groupby("asset").agg(n=("p_vol","size"),p_vol=("p_vol","mean"),range=("p_range","mean"),eff=("eff","mean"),late=("late_share","mean")).round(3).to_string())
