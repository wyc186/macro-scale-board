# -*- coding: utf-8 -*-
import sys, json
sys.stdout.reconfigure(encoding="utf-8")
import numpy as np, pandas as pd
from config import RAW, OUT

def nw_t(y, x=None, lag=12):
    y=np.asarray(y,float); X=np.ones((len(y),1)) if x is None else np.column_stack([np.ones(len(y)),np.asarray(x,float)])
    b=np.linalg.lstsq(X,y,rcond=None)[0]; e=y-X@b; Xi=np.linalg.inv(X.T@X)
    S=(X*e[:,None]).T@(X*e[:,None])/len(y)
    for l in range(1,lag+1):
        W=(X[l:]*e[l:,None]).T@(X[:-l]*e[:-l,None])/len(y); S=S+(1-l/(lag+1))*(W+W.T)
    V=Xi@(len(y)*S)@Xi; return float(b[-1]), float(b[-1]/np.sqrt(V[-1,-1]))

df=pd.read_pickle(RAW/"kp_sent"/"panel.pkl").sort_values("date").set_index("date")
comp=df[["sent","cta","macro"]].mean(axis=1)
f60=(df.nh.shift(-60)/df.nh-1)*100
d=pd.DataFrame({"comp":comp,"f60":f60}).dropna()
n=len(d); rho=d.comp.corr(d.f60,method="spearman")
print("n",n,"rho",round(rho,3),"naive t",round(rho*np.sqrt((n-2)/(1-rho*rho)),2))
print("NW60 t",round(nw_t(d.f60.rank().values,d.comp.rank().values,60)[1],2))
rng=np.random.default_rng(20261224); bs=[]
for _ in range(1000):
    ix=np.concatenate([np.arange(s,s+60)%n for s in rng.integers(0,n,int(np.ceil(n/60)))])[:n]
    bs.append(d.iloc[ix].comp.corr(d.iloc[ix].f60,method="spearman"))
print("boot CI",round(np.percentile(bs,2.5),2),round(np.percentile(bs,97.5),2),"p",round(2*min((np.array(bs)>=0).mean(),(np.array(bs)<=0).mean()),3))
ph=[d.iloc[o::60].comp.corr(d.iloc[o::60].f60,method="spearman") for o in range(60)]
print("phase neg count", sum(1 for x in ph if x<0), "/60", "median", round(float(np.nanmedian(ph)),2), "range", round(min(ph),2), round(max(ph),2))

entry=(comp<20)&(comp.shift(1)>=20); sig=list(comp.index[entry]); print("signals",len(sig))
idxs=[comp.index.get_loc(t) for t in sig]
print("signal dates", [str(t.date()) for t in sig])
ov=sum(1 for i in range(len(idxs)) for j in range(i+1,len(idxs)) if idxs[j]-idxs[i]<60)
print("overlapping pairs (<60d):",ov)
y=f60[entry].dropna(); print("mean",round(y.mean(),1),"win",int(round((y>0).mean()*100)),"len",len(y))
print("HAC mean on signal f60 (lag60):", round(nw_t(y.values,None,60)[1],2) if len(y)>2 else None)
# daily regression f60 ~ entry
dd=f60.dropna(); ee=entry.reindex(dd.index).fillna(False).astype(float)
print("daily f60~entry: slope",round(nw_t(dd.values,ee.values,60)[0],2),"t",round(nw_t(dd.values,ee.values,60)[1],2))
# f20 ic
f20=(df.nh.shift(-20)/df.nh-1)*100; d20=pd.DataFrame({"comp":comp,"f20":f20}).dropna(); print("IC20",round(d20.comp.corr(d20.f20,method="spearman"),2),"NW20",round(nw_t(d20.f20.rank().values,d20.comp.rank().values,20)[1],2))