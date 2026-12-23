import sys
try: sys.stdout.reconfigure(encoding="utf-8")
except: pass
import numpy as np, pandas as pd, akshare as ak
from pathlib import Path
from config import RAW

dy = ak.stock_a_gxl_lg(); dy["日期"] = pd.to_datetime(dy["日期"])
dy = dy.set_index("日期")["股息率"].astype(float).sort_index()
cn10 = pd.read_pickle(RAW / "bonds_long.pkl")["cn10"]
sp = (dy.resample("ME").last() - cn10.resample("ME").last()).dropna()
h = ak.stock_zh_index_daily(symbol="sh000300"); h["date"] = pd.to_datetime(h["date"])
px = h.set_index("date")["close"].astype(float).sort_index().resample("ME").last()
px.index = px.index.to_period("M").to_timestamp("M")
f12 = (px.shift(-12) / px - 1) * 100

med = sp.rolling(60, min_periods=36).median()
dev = sp - med
chg12 = sp.diff(12)
d = pd.DataFrame({"sp": sp, "dev": dev, "chg": chg12, "f12": f12}).dropna()
print("样本 %d 月：%s -> %s" % (len(d), d.index[0].date(), d.index[-1].date()))
print()
print("== 连续相关（Spearman vs 未来12个月）==")
for c, lab in [("sp", "利差原值"), ("dev", "偏离60月中位"), ("chg", "利差12月变化")]:
    print("  %-12s %+.3f" % (lab, d[c].corr(d.f12, method="spearman")))
print()
print("== 偏离值五分位（含前视，仅供对照）==")
d["q"] = pd.qcut(d.dev, 5, labels=["最低", "2", "3", "4", "最高"])
print(d.groupby("q", observed=True).agg(n=("f12","size"),
      未来12M=("f12", lambda s: round(s.mean(),1)),
      胜率=("f12", lambda s: round((s>0).mean()*100))).to_string())
print()
print("== 走前检验：偏离值跌破过去 20 分位 ==")
rows = []
for i in range(60, len(d)):
    hist = d.dev.iloc[:i]
    thr = hist.quantile(0.2)
    rows.append({"low": d.dev.iloc[i] <= thr, "f12": d.f12.iloc[i], "date": d.index[i]})
w = pd.DataFrame(rows).set_index("date")
print("  触发 %d / %d 个月" % (int(w.low.sum()), len(w)))
for flag in [True, False]:
    x = w[w.low == flag]
    if not len(x):
        continue
    print("  low=%-5s n=%3d  未来12M %+6.1f%%  胜率 %.0f%%" % (flag, len(x), x.f12.mean(), (x.f12>0).mean()*100))
lm = w[w.low]
if len(lm):
    print("  触发月份：" + " ".join(t.strftime("%Y-%m") for t in lm.index))