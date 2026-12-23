import pandas as pd, numpy as np
from util import read_cache
dxy=read_cache("dxy")["dxy"].dropna()
us=pd.read_pickle("../data/raw/index/US_INX.pkl")["close"].dropna()
b=read_cache("bonds")
d=pd.DataFrame({"dxy":dxy,"spx":us}).dropna()
d["dxy20"]=d["dxy"].pct_change(20)*100
d["spx20"]=d["spx"].pct_change(20)*100
d["spx1"]=d["spx"].pct_change()*100
d["us10_20"]=b["us10"].reindex(d.index).diff(20)

now=d.iloc[-1]
print("== 当下 ==")
print(f"DXY 20日: {now.dxy20:.2f}%  | S&P 20日: {now.spx20:.2f}%  | 美10Y 20日变化: {now.us10_20:.2f}bp")
print(f"DXY 20日变化历史分位(5y): {(d['dxy20'].iloc[-1250:]<now.dxy20).mean()*100:.1f}%")

print()
print("== 相关性（全样本 1996-2026）==")
print("corr(DXY20, S&P20) =", round(d["dxy20"].corr(d["spx20"]),3))
print("corr(DXY20, S&P次日) =", round(d["dxy20"].corr(d["spx1"]).__float__(),4))
d2=d.dropna(subset=["dxy20","spx1"])
print("corr(DXY20, S&P次日) 有效样本:", round(d2["dxy20"].corr(d2["spx1"]),4), len(d2))
last4=d2.iloc[-1250:]
print("corr 近5年:", round(last4["dxy20"].corr(last4["spx1"]),4))

print()
print("== 条件均值：DXY 20日涨幅 > +3% 时 ==")
cond=d2[d2["dxy20"]>3]
print(f"n={len(cond)}  S&P当日均值={cond.spx1.mean():.3f}%  次日? 胜率={ (cond.spx1>0).mean()*100:.1f}%")
cond2=d2[d2["dxy20"]<-3]
print(f"DXY<-3%: n={len(cond2)}  S&P当日均值={cond2.spx1.mean():.3f}%  胜率={(cond2.spx1>0).mean()*100:.1f}%")

print()
print("== 美元走强时，利率是否同步 ==")
print("DXY20 与 美10Y20日变化 corr:", round(d.dropna(subset=["us10_20"])["dxy20"].corr(d.dropna(subset=["us10_20"])["us10_20"]),3))
