# -*- coding: utf-8 -*-
import sys, json
sys.stdout.reconfigure(encoding="utf-8")
import numpy as np, pandas as pd, akshare as ak
from config import RAW, CACHE, OUT

def nw_t(y, x=None, lag=12):
    y=np.asarray(y,float); X=np.ones((len(y),1)) if x is None else np.column_stack([np.ones(len(y)),np.asarray(x,float)])
    b=np.linalg.lstsq(X,y,rcond=None)[0]; e=y-X@b; Xi=np.linalg.inv(X.T@X)
    S=(X*e[:,None]).T@(X*e[:,None])/len(y)
    for l in range(1,lag+1):
        W=(X[l:]*e[l:,None]).T@(X[:-l]*e[:-l,None])/len(y); S=S+(1-l/(lag+1))*(W+W.T)
    V=Xi@(len(y)*S)@Xi; return float(b[-1]), float(b[-1]/np.sqrt(V[-1,-1]))

print("====== T4 ======")
flow=pd.read_pickle(CACHE/"etf_flow.pkl")["flow_norm"].dropna(); fm=flow.resample("ME").mean()
h=ak.stock_zh_index_daily(symbol="sh000300"); h["date"]=pd.to_datetime(h["date"])
px=h.set_index("date")["close"].astype(float).sort_index(); pm=px.resample("ME").last()
ma200=px.rolling(200).mean().resample("ME").last(); trend=(pm>ma200).astype(int)
d5=pd.DataFrame({"flow":fm,"trend":trend}).dropna()
d5["fpct"]=d5.flow.rolling(24,min_periods=12).apply(lambda s:(s<s.iloc[-1]).mean()*100)
d5=d5.dropna()
g=(d5.trend==0)&(d5.fpct>=50); print("n group", int(g.sum()), "n total",len(d5))
f24=(pm.shift(-24)/pm-1)*100
y=f24.reindex(d5.index[g]).dropna(); print("mean",round(y.mean(),1),"win",int(round((y>0).mean()*100)), "len", len(y))
print("HAC lag24 mean t", round(nw_t(y.values,None,24)[1],2))
# block bootstrap on d5 rows (block 24)
rng=np.random.default_rng(20261224); bs=[]; nn=len(d5)
for _ in range(2000):
    ix=np.concatenate([np.arange(s,s+24)%nn for s in rng.integers(0,nn,int(np.ceil(nn/24)))])[:nn]
    s=d5.iloc[ix]; gg=(s.trend==0)&(s.fpct>=50)
    if gg.sum()>0:
        vv=f24.reindex(s.index[gg]).dropna()
        if len(vv)>0: bs.append(vv.mean())
print("boot mean CI", round(np.percentile(bs,2.5),1), round(np.percentile(bs,97.5),1), "len",len(bs))
print("phase:", [(o,int(((d5.iloc[o::24].trend==0)&(d5.iloc[o::24].fpct>=50)).sum())) for o in range(24)][:24])
