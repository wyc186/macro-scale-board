import sys
try: sys.stdout.reconfigure(encoding="utf-8")
except: pass
import numpy as np, pandas as pd, akshare as ak
from pathlib import Path
from config import CACHE, RAW

# 商品：21 品种等权（用缓存的主连价格）
fut = pd.read_pickle(CACHE / "futures.pkl")
fut = fut.dropna(how="all")
# 用各品种月度收益的等权平均，避免价格量纲差异
mret = fut.resample("ME").last().pct_change()
cmd = mret.mean(axis=1) * 100
cmd3 = cmd.rolling(3).sum()

# 通胀：CPI 同比
cpi = pd.read_pickle(RAW / "cpi_yoy.pkl")
cpi_m = cpi.resample("ME").last().reindex(cmd.index, method="ffill")

# 沪深300 下月收益
h = ak.stock_zh_index_daily(symbol="sh000300")
h["date"] = pd.to_datetime(h["date"])
px = h.set_index("date")["close"].astype(float).sort_index()
ret = px.resample("ME").last().pct_change().shift(-1) * 100
ret.index = ret.index.to_period("M").to_timestamp("M")

d = pd.DataFrame({"cmd3": cmd3, "cpi": cpi_m, "ret_next": ret}).dropna()
print("样本 %d 个月：%s -> %s" % (len(d), d.index.min().date(), d.index.max().date()))
print("商品3月收益 均值 %+.2f%%  通胀 均值 %.1f%%" % (d.cmd3.mean(), d.cpi.mean()))
print()

# 简单相关
print("corr(商品3月, 下月沪深300) = %+.3f" % d.cmd3.corr(d.ret_next))
print("corr(通胀,     下月沪深300) = %+.3f" % d.cpi.corr(d.ret_next))
print()

# 交互回归
X = np.column_stack([np.ones(len(d)), d.cmd3 / 10, (d.cmd3 / 10) * d.cpi])
y = d.ret_next.values
beta, *_ = np.linalg.lstsq(X, y, rcond=None)
resid = y - X @ beta
n, k = len(d), 3
s2 = (resid @ resid) / (n - k)
se = np.sqrt(np.diag(s2 * np.linalg.inv(X.T @ X)))
print("ret_next = a + b*(商品3月/10) + c*(商品3月/10 * CPI)")
for nm, bb, ss in zip(["a", "b", "c(交互)"], beta, se):
    print("  %-8s 系数 %+8.4f  标准误 %7.4f  t %+5.2f" % (nm, bb, ss, bb / ss))
print()
print("按通胀推算斜率：")
for q in [0, 1, 2, 3, 4, 5]:
    print("  CPI %+.1f%% -> 斜率 %+.3f" % (q, beta[1] + beta[2] * q))