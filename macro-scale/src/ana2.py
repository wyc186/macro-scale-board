import pandas as pd, numpy as np
from util import read_cache
dxy=read_cache("dxy")["dxy"].dropna()
spx=pd.read_pickle("../data/raw/index/US_INX.pkl")["close"].dropna()
b=read_cache("bonds")
d=pd.DataFrame({"dxy":dxy,"spx":spx}).dropna()
d["dxy20"]=d["dxy"].pct_change(20)*100
d["spx20"]=d["spx"].pct_change(20)*100
d["spx1"]=d["spx"].pct_change()*100
d=d.dropna()

strong=d[d.dxy20>3]
print("DXY20>3% 拆两种：")
a=strong[strong.spx20>0]; c=strong[strong.spx20<=0]
print(f"  美元强+股强(n={len(a)}): 当日S&P均值 {a.spx1.mean():+.3f}% 胜率 {(a.spx1>0).mean()*100:.1f}%")
print(f"  美元强+股弱(n={len(c)}): 当日S&P均值 {c.spx1.mean():+.3f}% 胜率 {(c.spx1>0).mean()*100:.1f}%")
weak=d[d.dxy20<-3]
a2=weak[weak.spx20>0]; c2=weak[weak.spx20<=0]
print(f"  美元弱+股强(n={len(a2)}): {a2.spx1.mean():+.3f}% 胜率 {(a2.spx1>0).mean()*100:.1f}%")
print(f"  美元弱+股弱(n={len(c2)}): {c2.spx1.mean():+.3f}% 胜率 {(c2.spx1>0).mean()*100:.1f}%")

u10=b["us10"].dropna()
print()
print("美10Y 20日变化:", round(u10.iloc[-1]-u10.iloc[-21],3), "bp")
print("美10Y 60日变化:", round(u10.iloc[-1]-u10.iloc[-61],3), "bp")
print("美2Y 20日变化:", round(b["us2"].dropna().iloc[-1]-b["us2"].dropna().iloc[-21],3))
print("S&P 12-07 close:", round(spx.iloc[-1],2), " last date:", spx.index[-1].date())
print("DXY last:", round(dxy.iloc[-1],2), dxy.index[-1].date())
