import sys
try: sys.stdout.reconfigure(encoding="utf-8")
except: pass
import numpy as np, pandas as pd, akshare as ak
from pathlib import Path
from config import CACHE

m = pd.read_pickle(CACHE / "margin.pkl")
b = m["margin_bal"].dropna()
h = ak.stock_zh_index_daily(symbol="sh000300"); h["date"] = pd.to_datetime(h["date"])
px = h.set_index("date")["close"].astype(float).sort_index()
mb = b.resample("ME").last(); chg = b.pct_change(20).resample("ME").last() * 100
ret = px.resample("ME").last().pct_change().shift(-1) * 100
d = pd.DataFrame({"bal": mb, "chg": chg, "ret": ret}).dropna()
d["lvl"] = d.bal.rolling(60, min_periods=24).apply(lambda s: (s < s.iloc[-1]).mean() * 100)
d = d.dropna(); d["z"] = (d.lvl - 50) / 50

preds = []
start = 48
while start + 6 <= len(d):
    tr = d.iloc[:start]; te = d.iloc[start:start+6]
    X = np.column_stack([np.ones(len(tr)), tr.chg, tr.chg * tr.z])
    beta, *_ = np.linalg.lstsq(X, tr.ret.values, rcond=None)
    Xt = np.column_stack([np.ones(len(te)), te.chg, te.chg * te.z])
    preds.append(pd.Series(Xt @ beta, index=te.index))
    start += 6
p = pd.concat(preds)
oos = pd.DataFrame({"pred": p, "ret": d.ret.reindex(p.index), "lvl": d.lvl.reindex(p.index)}).dropna()
print("合并样本外 n=%d" % len(oos))
oos["ab"] = oos.pred.abs()
oos["q"] = pd.qcut(oos.ab, 3, labels=["预测最弱", "中", "预测最强"])
t = oos.groupby("q", observed=True).agg(n=("ret", "size"),
        平均预测=("pred", lambda s: round(s.mean(), 2)),
        实际均值=("ret", lambda s: round(s.mean(), 2)),
        命中率=("ret", lambda s: 0))
t["命中率"] = oos.groupby("q", observed=True).apply(lambda g: round((np.sign(g.pred) == np.sign(g.ret)).mean() * 100, 1))
print(t.to_string())
print()
print("四象限（预测方向 x 实际方向）：")
oos["ps"] = np.sign(oos.pred); oos["rs"] = np.sign(oos.ret)
print(pd.crosstab(oos.ps, oos.rs, normalize=True).round(3).to_string())