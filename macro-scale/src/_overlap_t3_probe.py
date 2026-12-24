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

m = pd.read_pickle(CACHE / "margin.pkl"); b = m["margin_bal"].dropna()
logb = np.log(b); ch = b.pct_change(20)*100; W=1260
zl = (logb-logb.rolling(W,min_periods=500).mean())/logb.rolling(W,min_periods=500).std()
zc = (ch-ch.rolling(W,min_periods=500).mean())/ch.rolling(W,min_periods=500).std()
T=(0.8*(-zl).clip(-1,1)+0.2*(-zc).clip(-1,1)).dropna()
h=ak.stock_zh_index_daily(symbol="sh000300"); h["date"]=pd.to_datetime(h["date"])
px=h.set_index("date")["close"].astype(float).sort_index().resample("ME").last()
px.index=px.index.to_period("M").to_timestamp("M")
f6=(px.shift(-6)/px-1)*100; f12=(px.shift(-12)/px-1)*100
mt=T.resample("ME").mean(); mz=zl.resample("ME").last()
d=pd.DataFrame({"T":mt,"zl":mz,"f6":f6,"f12":f12}).dropna(subset=["zl"])
_lo=d.zl.expanding(min_periods=24).quantile(0.25).shift(1); _hi=d.zl.expanding(min_periods=24).quantile(0.75).shift(1)
d=d[_lo.notna()].copy()
d["q"]=np.where(d.zl<_lo.loc[d.index],1,np.where(d.zl<_hi.loc[d.index],3,2))
dd=d.dropna(subset=["f12"]); n=len(dd); print("n",n,d.index[0].date(),d.index[-1].date())
rho=dd["T"].corr(dd.f12,method="spearman"); print("IC12",round(rho,3),"naive t",round(rho*np.sqrt((n-2)/(1-rho*rho)),2))
print("NW12 t", round(nw_t(dd.f12.rank().values, dd["T"].rank().values, 12)[1],2))
rng=np.random.default_rng(20261224); bs=[]
for _ in range(2000):
    ix=np.concatenate([np.arange(s,s+12)%n for s in rng.integers(0,n,int(np.ceil(n/12)))])[:n]
    bs.append(dd.iloc[ix]["T"].corr(dd.iloc[ix].f12,method="spearman"))
print("boot CI", round(np.percentile(bs,2.5),2), round(np.percentile(bs,97.5),2), "p", round(2*min((np.array(bs)>=0).mean(),(np.array(bs)<=0).mean()),3))
print("phases", [round(dd.iloc[o::12]["T"].corr(dd.iloc[o::12].f12,method="spearman"),2) for o in range(12)])
print("phase pos count", sum(1 for o in range(12) if dd.iloc[o::12]["T"].corr(dd.iloc[o::12].f12,method="spearman")>0))
dd6=d.dropna(subset=["f6"]); print("IC6",round(dd6["T"].corr(dd6.f6,method="spearman"),2),"n",len(dd6),"NW6 t",round(nw_t(dd6.f6.rank().values,dd6["T"].rank().values,6)[1],2))
print(dd.groupby("q").f12.agg(["size","mean"]).round(1).to_dict())
q1=dd[dd.q==1].f12; q4=dd[dd.q==3].f12
print("Q1-Q4 diff", round(q1.mean()-q4.mean(),1))
print("all d n", len(d), d.q.value_counts().to_dict())
