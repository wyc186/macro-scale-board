import pandas as pd, numpy as np, math, json
from pathlib import Path
OUT=Path("../outputs"); df=pd.read_csv(OUT/"backtest_monthly.csv")
df=df[df.N>=3].dropna(subset=["ret_hs300"]).copy()
def sp(x,y):
    rx=pd.Series(x).rank(); ry=pd.Series(y).rank(); return float(np.corrcoef(rx,ry)[0,1])
def pv(r,n):
    if n<3 or abs(r)>=1: return 0.0 if abs(r)>=1 else 1.0
    t=r*math.sqrt((n-2)/(1-r**2)); return float(2*(1-0.5*(1+math.erf(abs(t)/math.sqrt(2)))))
df["bin"]=pd.cut(df.R,[0.5,0.6,0.7,0.8,0.9,1.001],labels=["0.50-0.60","0.60-0.70","0.70-0.80","0.80-0.90","0.90-1.00"])
print("== 固定区间（5 组）==")
t=df.groupby("bin",observed=True).agg(n=("ret_hs300","size"),hs300=("ret_hs300","mean"),cmdty=("ret_cmdty","mean"))
t["hs300"]=(t.hs300*100).round(2); t["cmdty"]=(t.cmdty*100).round(2)
print(t.to_string())
ok=t[t.n>=3]
if len(ok)>=4:
    print(f"  rho(hs300)={sp(range(len(ok)),ok.hs300.values):+.2f} p={pv(sp(range(len(ok)),ok.hs300.values),len(ok)):.3f}")
print()
print("== 单架天平 IC（事后诊断，不用于改规则）==")
for k in ["T1","T3","T5","T4","T4","T2"]:
    c=df[k].corr(df.ret_hs300)
    print(f"  {k}: IC={c:+.3f}  p={pv(c,len(df)):.3f}")
print()
print("== 按方向 D 分组 ==")
print(df.groupby("D").agg(n=("ret_hs300","size"),hs300=("ret_hs300",lambda s:round(s.mean()*100,2))).to_string())
print()
print("== 按 N 分组 ==")
print(df.groupby("N").agg(n=("ret_hs300","size"),hs300=("ret_hs300",lambda s:round(s.mean()*100,2))).to_string())
