import sys
sys.stdout.reconfigure(encoding="utf-8")
import numpy as np, pandas as pd
from config import RAW
df=pd.read_pickle(RAW/"kp_sent"/"panel.pkl").sort_values("date").set_index("date")
comp=df[["sent","cta","macro"]].mean(axis=1)
f60=(df.nh.shift(-60)/df.nh-1)*100
entry=(comp<20)&(comp.shift(1)>=20)
sig=list(comp.index[entry])
pos=[comp.index.get_loc(t) for t in sig]
# cluster: gap < 60 days
cl=[]; cur=[pos[0]]
for i in range(1,len(pos)):
    if pos[i]-pos[i-1] < 60: cur.append(pos[i])
    else: cl.append(cur); cur=[pos[i]]
cl.append(cur)
print("clusters",len(cl), [len(c) for c in cl])
vals=[]
for c in cl:
    vv=[f60.iloc[i] for i in c if not np.isnan(f60.iloc[i])]
    if vv: vals.append(np.mean(vv))
vals=np.array(vals); print("cluster count with f60",len(vals),"mean",round(vals.mean(),1),"win",int(round((vals>0).mean()*100)))
print("orig signal f60 mean", round(np.nanmean(f60.iloc[pos]),1))
print("signal win incl nan", round((f60.iloc[pos]>0).mean()*100), "excl", round((f60.iloc[pos].dropna()>0).mean()*100), "n_valid", f60.iloc[pos].notna().sum())
