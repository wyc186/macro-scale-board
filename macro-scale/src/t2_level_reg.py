import sys
try: sys.stdout.reconfigure(encoding="utf-8")
except: pass
import numpy as np, pandas as pd, akshare as ak
from config import CACHE
m = pd.read_pickle(CACHE / "margin.pkl")
b = m["margin_bal"].dropna()
h = ak.stock_zh_index_daily(symbol="sh000300"); h["date"] = pd.to_datetime(h["date"])
px = h.set_index("date")["close"].astype(float).sort_index()
mb = b.resample("ME").last()
nb = b.pct_change(20).resample("ME").last() * 100
ret = px.resample("ME").last().pct_change().shift(-1) * 100
d = pd.DataFrame({"bal": mb, "chg": nb, "ret_next": ret}).dropna()
d["lvl"] = d.bal.rolling(60, min_periods=24).apply(lambda s: (s < s.iloc[-1]).mean() * 100)
d = d.dropna()
d["z_lvl"] = (d.lvl - d.lvl.mean()) / d.lvl.std()
d["z_chg"] = (d.chg - d.chg.mean()) / d.chg.std()
y = d.ret_next.values
def reg(cols, label):
    X = np.column_stack([np.ones(len(d))] + [d[c].values for c in cols])
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    resid = y - X @ beta; n, k = X.shape
    s2 = resid @ resid / (n - k)
    se = np.sqrt(np.diag(s2 * np.linalg.inv(X.T @ X)))
    print(label)
    for nm, bb, ss in zip(["常数"] + cols, beta, se):
        print("   %-8s 系数 %+8.3f  t %+5.2f" % (nm, bb, bb/ss))
    print()
reg(["z_lvl"], "ret ~ level")
reg(["z_lvl", "z_chg"], "ret ~ level + change")
print("lvl 分布:", d.lvl.describe().round(1).to_dict())
print("当前 z_lvl %.2f  z_chg %.2f" % (d.z_lvl.iloc[-1], d.z_chg.iloc[-1]))