import sys
try: sys.stdout.reconfigure(encoding="utf-8")
except: pass
import numpy as np, pandas as pd, akshare as ak
sh = ak.macro_china_shibor_all()
sh["日期"] = pd.to_datetime(sh["日期"])
sh = sh.set_index("日期").sort_index()
cols = [c for c in sh.columns if c.endswith("-定价")]
sh = sh[cols].astype(float)
print("shibor", sh.index[0].date(), "->", sh.index[-1].date(), cols[:6])
h = ak.stock_zh_index_daily(symbol="sh000300"); h["date"] = pd.to_datetime(h["date"])
px = h.set_index("date")["close"].astype(float).sort_index().resample("ME").last()
px.index = px.index.to_period("M").to_timestamp("M")
m = sh.resample("ME").last()
d = m.join(pd.DataFrame({"f12": (px.shift(-12)/px-1)*100, "f1": (px.shift(-1)/px-1)*100}))
for c in cols[:6]:
    x = d[[c, "f12"]].dropna()
    if len(x) < 30: continue
    print("%-8s level IC12 %+0.2f | 20d变化 IC12 %+0.2f" % (c,
        x[c].corr(x.f12, method="spearman"),
        x[c].diff().dropna().corr(x.f12.reindex(d.index).diff().dropna(), method="spearman") if False else float("nan")))
