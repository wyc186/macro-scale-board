import sys
try: sys.stdout.reconfigure(encoding="utf-8")
except: pass
import numpy as np, pandas as pd, akshare as ak
from pathlib import Path
from config import CACHE, RAW

fut = pd.read_pickle(CACHE / "futures.pkl").dropna(how="all")
cmd = (fut.resample("ME").last().pct_change().mean(axis=1) * 100)
cmd3 = cmd.rolling(3).sum()

p = RAW / "ppi_yoy.pkl"
if p.exists():
    ppi = pd.read_pickle(p)
else:
    d = ak.macro_china_ppi_yearly().dropna(subset=["今值"])
    d["日期"] = pd.to_datetime(d["日期"])
    ppi = d.set_index("日期")["今值"].astype(float).sort_index()
    ppi.to_pickle(p)
ppi_m = ppi.resample("ME").last().reindex(cmd.index, method="ffill")

h = ak.stock_zh_index_daily(symbol="sh000300")
h["date"] = pd.to_datetime(h["date"])
px = h.set_index("date")["close"].astype(float).sort_index()
ret = px.resample("ME").last().pct_change().shift(-1) * 100
ret.index = ret.index.to_period("M").to_timestamp("M")

d = pd.DataFrame({"cmd3": cmd3, "ppi": ppi_m, "ret_next": ret}).dropna()
print("样本 %d 个月：%s -> %s  PPI 均值 %.1f%%" % (len(d), d.index.min().date(), d.index.max().date(), d.ppi.mean()))
print("corr(PPI, 下月沪深300) = %+.3f" % d.ppi.corr(d.ret_next))
print()
X = np.column_stack([np.ones(len(d)), d.cmd3 / 10, (d.cmd3 / 10) * d.ppi])
y = d.ret_next.values
beta, *_ = np.linalg.lstsq(X, y, rcond=None)
resid = y - X @ beta
n, k = len(d), 3
se = np.sqrt(np.diag((resid @ resid) / (n - k) * np.linalg.inv(X.T @ X)))
print("ret_next = a + b*(商品3月/10) + c*(商品3月/10 * PPI)")
for nm, bb, ss in zip(["a", "b", "c(交互)"], beta, se):
    print("  %-8s 系数 %+8.4f  标准误 %7.4f  t %+5.2f" % (nm, bb, ss, bb / ss))
print()
print("按 PPI 推算斜率：")
for q in [-4, -2, 0, 2, 4, 6]:
    print("  PPI %+.0f%% -> 斜率 %+.3f" % (q, beta[1] + beta[2] * q))