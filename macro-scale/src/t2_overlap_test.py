# -*- coding: utf-8 -*-
"""T2 走前样本重叠：用 HAC / 不重叠子样本 / 块自助法复核 12M 证据。
不改变 T2 的规则与打分；只是把证据的显著性口径改对。"""
import sys, json
try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass
from pathlib import Path
import numpy as np, pandas as pd

OUT = Path(__file__).resolve().parents[1] / "outputs"
RAW = OUT.parent / "data" / "raw"
KP = OUT / "kp"

dy = pd.read_pickle(RAW / "gxl.pkl")["gxl"]
cn10 = pd.read_pickle(RAW / "bonds_long.pkl")["cn10"]
sp = (dy.resample("ME").last() - cn10.resample("ME").last()).dropna()
med = sp.rolling(60, min_periods=36).median()
dev = (sp - med).dropna()

lo_line = dev.expanding(min_periods=36).quantile(1/3).shift(1)
hi_line = dev.expanding(min_periods=36).quantile(2/3).shift(1)
thr = dev.expanding(min_periods=36).quantile(0.2).shift(1)

full = RAW / "index" / "sh000300_full.pkl"
if full.exists():
    h = pd.read_pickle(full)
else:
    import akshare as ak
    h = ak.stock_zh_index_daily(symbol="sh000300")
h["date"] = pd.to_datetime(h["date"])
px = h.set_index("date")["close"].astype(float).sort_index().resample("ME").last()
px.index = px.index.to_period("M").to_timestamp("M")
f12 = (px.shift(-12) / px - 1) * 100
f6 = (px.shift(-6) / px - 1) * 100

d = pd.DataFrame({"dev": dev, "lo": lo_line, "hi": hi_line, "thr": thr, "f6": f6, "f12": f12}).dropna()
d["warn"] = d.dev <= d.thr
n = len(d); nw = int(d.warn.sum()); no = n - nw
w = d[d.warn]; ok = d[~d.warn]
print("n", n, "warn", nw, "ok", no, d.index[0].date(), d.index[-1].date())
print("warn mean %.1f win %.0f | ok mean %.1f win %.0f" % (w.f12.mean(), (w.f12>0).mean()*100, ok.f12.mean(), (ok.f12>0).mean()*100))

def ols(y, x):
    X = np.column_stack([np.ones(len(x)), x])
    b = np.linalg.lstsq(X, y, rcond=None)[0]
    e = y - X @ b
    return b, X, e

y = d.f12.values; x = d.warn.astype(float).values
b, X, e = ols(y, x)
print("beta", b[1], "raw t(iid)", b[1]/np.sqrt(np.linalg.inv(X.T@X)[1,1]* (e@e)/(len(y)-2)))

def nw_t(X, e, L):
    XtX_inv = np.linalg.inv(X.T @ X)
    T = len(e)
    S = (X * e[:, None]).T @ (X * e[:, None]) / T
    for l in range(1, L + 1):
        W = (X[l:] * e[l:, None]).T @ (X[:-l] * e[:-l, None]) / T
        S = S + (1 - l/(L+1)) * (W + W.T)
    V = XtX_inv @ (T * S) @ XtX_inv
    return b[1] / np.sqrt(V[1,1]), V[1,1]

for L in (6, 12, 18, 24):
    t, v = nw_t(X, e, L)
    print("NW lag %2d t=%.2f" % (L, t))

# 不重叠：12 个相位（每 12 个月抽 1 个月）
phase = []
for off in range(12):
    sub = d.iloc[off::12]
    if sub.warn.any() and (~sub.warn).any():
        phase.append((off, int(sub.warn.sum()), float(sub[sub.warn].f12.mean()), float(sub[~sub.warn].f12.mean()), len(sub)))
print("phase nonoverlap n_valid", len(phase), "warn<ok count", sum(1 for p in phase if p[2] < p[3]))
for p in phase[:12]: print("  ", p)

# 年度不重叠（12 月）
ann = d[d.index.month == 12]
print("annual n", len(ann), "warn", int(ann.warn.sum()), "warn_mean", ann[ann.warn].f12.mean() if ann.warn.any() else None, "ok_mean", ann[~ann.warn].f12.mean())

# 块自助法（12 月块，circular）
rng = np.random.default_rng(20261224)
B = 2000; Lb = 12; diffs = []
obs = w.f12.mean() - ok.f12.mean()
for _ in range(B):
    s = []
    for __ in range(int(np.ceil(n / Lb))):
        st = rng.integers(0, n)
        s.extend(range(st, st + Lb))
    idx = np.array(s) % n
    dd = d.iloc[idx]
    if dd.warn.any() and (~dd.warn).any():
        diffs.append(dd[dd.warn].f12.mean() - dd[~dd.warn].f12.mean())
diffs = np.array(diffs)
lo, hi = np.percentile(diffs, [2.5, 97.5])
pval = 2 * min((diffs >= 0).mean(), (diffs <= 0).mean())
print("block bootstrap obs %.2f CI [%.2f, %.2f] p=%.3f" % (obs, lo, hi, pval))

res = {"period": "%s ~ %s" % (d.index[0].strftime("%Y-%m"), d.index[-1].strftime("%Y-%m")), "n": n, "n_warn": nw, "n_ok": no,
       "warn_12m": round(float(w.f12.mean()), 1), "ok_12m": round(float(ok.f12.mean()), 1),
       "warn_win": int(round((w.f12 > 0).mean() * 100)), "ok_win": int(round((ok.f12 > 0).mean() * 100)),
       "diff": round(float(obs), 1), "nw_lag12_t": round(float(nw_t(X, e, 12)[0]), 2),
       "nw_lag18_t": round(float(nw_t(X, e, 18)[0]), 2),
       "boot_ci": [round(float(lo), 1), round(float(hi), 1)], "boot_p": round(float(pval), 3),
       "phase_valid": len(phase), "phase_warn_lt_ok": int(sum(1 for p in phase if p[2] < p[3])),
       "annual_n": int(len(ann)), "annual_warn": int(ann.warn.sum())}
(KP / "t2_overlap_test.json").write_text(json.dumps(res, ensure_ascii=False), encoding="utf-8")
print(json.dumps(res, ensure_ascii=False))