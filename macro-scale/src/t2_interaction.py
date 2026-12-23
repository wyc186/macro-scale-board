import sys
try: sys.stdout.reconfigure(encoding="utf-8")
except: pass
import numpy as np, pandas as pd, akshare as ak
from pathlib import Path
from config import CACHE, RAW
m = pd.read_pickle(CACHE / "margin.pkl")
b = m["margin_bal"].dropna()
h = ak.stock_zh_index_daily(symbol="sh000300")
h["date"] = pd.to_datetime(h["date"])
px = h.set_index("date")["close"].astype(float).sort_index()
mb = b.resample("ME").last()
nb = b.pct_change(20).resample("ME").last() * 100
ret = px.resample("ME").last().pct_change().shift(-1) * 100
d = pd.DataFrame({"bal": mb, "chg": nb, "ret_next": ret}).dropna()
d["lvl"] = d.bal.rolling(60, min_periods=24).apply(lambda s: (s < s.iloc[-1]).mean() * 100)
d = d.dropna()
d["chg_l"] = d.chg / 100.0
d["lvl_l"] = (d.lvl - 50) / 50.0
X = np.column_stack([np.ones(len(d)), d.chg_l, d.chg_l * d.lvl_l])
y = d.ret_next.values
beta, *_ = np.linalg.lstsq(X, y, rcond=None)
resid = y - X @ beta
n, k = len(d), 3
s2 = (resid @ resid) / (n - k)
cov = s2 * np.linalg.inv(X.T @ X)
se = np.sqrt(np.diag(cov))
tv = beta / se
print("样本 %d 个月" % n)
print("ret_next = a + b*chg + c*(chg*level_centered)")
for name, bb, ss, tt in zip(["a(常数)", "b(变化)", "c(交互)"], beta, se, tv):
    print("  %-14s 系数 %+8.4f  标准误 %7.4f  t %+5.2f" % (name, bb, ss, tt))
print()
print("含义：")
print("  b = %+.3f  -> 变化率本身的斜率（在水平中位 50 分位处）" % beta[1])
print("  c = %+.3f  -> 水平每偏离中位一档，斜率变化多少" % beta[2])
print()
print("按水平推算斜率 b + c*lvl_l：")
for lvl in [10, 30, 50, 70, 90]:
    z = (lvl - 50) / 50
    print("   水平 %2d 分位 -> 斜率 %+.3f" % (lvl, beta[1] + beta[2] * z))