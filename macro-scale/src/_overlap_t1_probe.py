# -*- coding: utf-8 -*-
"""T1/T3/T4/T5 的重叠样本校正（探数用）。"""
import sys, json
sys.stdout.reconfigure(encoding="utf-8")
import numpy as np, pandas as pd, akshare as ak
from pathlib import Path
from config import RAW, CACHE, OUT

def nw_t(y, x=None, lag=12):
    y = np.asarray(y, float)
    X = np.ones((len(y), 1)) if x is None else np.column_stack([np.ones(len(y)), np.asarray(x, float)])
    b = np.linalg.lstsq(X, y, rcond=None)[0]
    e = y - X @ b
    Xi = np.linalg.inv(X.T @ X)
    S = (X * e[:, None]).T @ (X * e[:, None]) / len(y)
    for l in range(1, lag + 1):
        W = (X[l:] * e[l:, None]).T @ (X[:-l] * e[:-l, None]) / len(y)
        S = S + (1 - l / (lag + 1)) * (W + W.T)
    V = Xi @ (len(y) * S) @ Xi
    return float(b[-1]), float(b[-1] / np.sqrt(V[-1, -1]))

def boot_stat(arr, statfn, block, B=2000, seed=20261224):
    n = len(arr); rng = np.random.default_rng(seed); out = []
    for _ in range(B):
        idx = np.concatenate([np.arange(s, s + block) % n for s in rng.integers(0, n, int(np.ceil(n / block)))[:int(np.ceil(n / block))]])[:n]
        v = statfn(arr[idx])
        if np.isfinite(v): out.append(v)
    out = np.asarray(out)
    return float(np.percentile(out, 2.5)), float(np.percentile(out, 97.5))

print("========== T1 ==========")
sc = json.load(open(OUT / "kp" / "t1_score.json", encoding="utf-8"))
m = pd.Series({pd.Timestamp(a): v for a, v in sc["series"][0]["data"]}).sort_index()
def idx(sym):
    h = ak.stock_zh_index_daily(symbol=sym); h["date"] = pd.to_datetime(h["date"])
    return h.set_index("date")["close"].astype(float).sort_index()
grow = idx("sz159915").resample("ME").last(); div = idx("sh510880").resample("ME").last()
grow.index = grow.index.to_period("M").to_timestamp("M"); div.index = div.index.to_period("M").to_timestamp("M")
f3g = (grow.shift(-3) / grow - 1) * 100; f3d = (div.shift(-3) / div - 1) * 100
d = pd.DataFrame({"score": m, "g3": f3g, "d3": f3d}).dropna()
d["rel"] = d.g3 - d.d3
n = len(d); print("n", n, d.index[0].date(), d.index[-1].date())
rho = d.score.corr(d.rel, method="spearman"); print("rho", round(rho,3), "naive t", round(rho*np.sqrt((n-2)/(1-rho*rho)),2))
rx = d.score.rank().values; ry = d.rel.rank().values
b, t = nw_t(ry, rx, 3); print("NW lag3 slope t", round(t,2), "slope", round(b,2))
lo,hi = boot_stat(np.arange(n), lambda ix: d.iloc[ix].score.corr(d.iloc[ix].rel, method="spearman"), 3)
print("boot CI", round(lo,3), round(hi,3))
for off in range(3):
    s = d.iloc[off::3]; print(" phase", off, len(s), round(s.score.corr(s.rel, method="spearman"),2))
top = (d.score >= 0.33).astype(float).values
print("top n", int(top.sum()), "g3", round(d.g3[top==1].mean(),2), "d3", round(d.d3[top==1].mean(),2), "rel", round(d.rel[top==1].mean(),2), "rest rel", round(d.rel[top==0].mean(),2))
b,t = nw_t(d.rel.values, top, 3); print("top-dummy NW t", round(t,2), "slope", round(b,2))
lo,hi = boot_stat(np.arange(n), lambda ix: d.iloc[ix].rel[d.iloc[ix].score.values>=0.33].mean()-d.iloc[ix].rel[d.iloc[ix].score.values<0.33].mean(), 3)
print("top boot CI", round(lo,1), round(hi,1))
print("top phases", [round(float(d.iloc[o::3].rel[d.iloc[o::3].score>=0.33].mean()-d.iloc[o::3].rel[d.iloc[o::3].score<0.33].mean()),1) for o in range(3)])
