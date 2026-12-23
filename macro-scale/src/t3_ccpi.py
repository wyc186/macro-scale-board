import sys
try: sys.stdout.reconfigure(encoding="utf-8")
except: pass
import numpy as np, pandas as pd, akshare as ak
from pathlib import Path
from config import RAW

p = Path("../data/raw/ccpi.pkl")
if p.exists():
    idx = pd.read_pickle(p)
else:
    d = ak.macro_china_commodity_price_index()
    d["日期"] = pd.to_datetime(d["日期"])
    idx = d.set_index("日期")["最新值"].astype(float).sort_index()
    idx.to_pickle(p)
print("商品价格指数 %s -> %s  n=%d" % (idx.index.min().date(), idx.index.max().date(), len(idx)))

cmd_m = idx.resample("ME").last()
cmd_ret = cmd_m.pct_change() * 100
cmd3 = cmd_ret.rolling(3).sum()

cpi = pd.read_pickle(RAW / "cpi_yoy.pkl")
ppi = pd.read_pickle(Path("../data/raw/ppi_yoy.pkl"))
cpi_m = cpi.resample("ME").last().reindex(cmd_m.index, method="ffill")
ppi_m = ppi.resample("ME").last().reindex(cmd_m.index, method="ffill")

h = ak.stock_zh_index_daily(symbol="sh000300")
h["date"] = pd.to_datetime(h["date"])
px = h.set_index("date")["close"].astype(float).sort_index()
ret = px.resample("ME").last().pct_change().shift(-1) * 100
ret.index = ret.index.to_period("M").to_timestamp("M")

d = pd.DataFrame({"cmd3": cmd3, "cpi": cpi_m, "ppi": ppi_m, "ret_next": ret}).dropna()
print("样本 %d 个月：%s -> %s" % (len(d), d.index.min().date(), d.index.max().date()))
print("corr(商品3月, 下月) = %+.3f   corr(CPI, 下月) = %+.3f   corr(PPI, 下月) = %+.3f"
      % (d.cmd3.corr(d.ret_next), d.cpi.corr(d.ret_next), d.ppi.corr(d.ret_next)))
print()
for infl_name in ["cpi", "ppi"]:
    X = np.column_stack([np.ones(len(d)), d.cmd3 / 10, (d.cmd3 / 10) * d[infl_name]])
    y = d.ret_next.values
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    resid = y - X @ beta
    n, k = len(d), 3
    se = np.sqrt(np.diag((resid @ resid) / (n - k) * np.linalg.inv(X.T @ X)))
    print("== 用 %s 做交互 ==" % infl_name.upper())
    for nm, bb, ss in zip(["a", "b(商品)", "c(交互)"], beta, se):
        print("   %-9s %+8.4f  se %6.3f  t %+5.2f" % (nm, bb, ss, bb / ss))
    print("   斜率随通胀: " + "  ".join("%+.0f%%->%+.2f" % (q, beta[1] + beta[2] * q) for q in [-3, 0, 3, 6]))
    print()