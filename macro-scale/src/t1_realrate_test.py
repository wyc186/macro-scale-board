# -*- coding: utf-8 -*-
"""T1 加实际利率（10Y − CPI）作为第六分项，检验是否改善。"""
import sys, json
try: sys.stdout.reconfigure(encoding="utf-8")
except: pass
import numpy as np, pandas as pd, akshare as ak
from pathlib import Path
from config import CACHE, RAW, PCT_WINDOW, PCT_MIN_N
OUT = Path(__file__).resolve().parents[1] / "outputs"


def roll_pct(s, w=PCT_WINDOW, mn=PCT_MIN_N):
    def f(x):
        v = x[-1]
        return 100.0 * ((x <= v).sum() - 0.5 * (x == v).sum()) / len(x)
    return s.rolling(w, min_periods=mn).apply(f, raw=True)


def low_good(p):
    return np.where(p.isna(), 0, np.where(p <= 20, 1, np.where(p >= 80, -1, 0)))


def idx(sym):
    h = ak.stock_zh_index_daily(symbol=sym)
    h["date"] = pd.to_datetime(h["date"])
    return h.set_index("date")["close"].astype(float).sort_index()


def main():
    w = pd.read_pickle(RAW / "bonds_wide.pkl")
    dxy = pd.read_pickle(CACHE / "dxy.pkl")["dxy"]
    cpi = pd.read_pickle(RAW / "cpi_yoy.pkl")
    cpi_d = cpi.resample("D").last().ffill()

    idx_all = w.index.union(dxy.index)
    cn10 = w["cn10"].reindex(idx_all).ffill()
    us2 = w["us2"].reindex(idx_all).ffill()
    us10 = w["us10"].reindex(idx_all).ffill()
    dx = dxy.reindex(idx_all).ffill()
    cp = cpi_d.reindex(idx_all, method="ffill")
    real = cn10 - cp

    s1 = pd.Series(low_good(roll_pct(cn10)), index=idx_all)
    hi = us2.shift(1).rolling(20).max(); lo = us2.shift(1).rolling(20).min()
    s2 = pd.Series(np.where(us2 > hi, -1, np.where(us2 < lo, 1, 0)), index=idx_all)
    ts = us10 - us2
    s3 = pd.Series(np.where(ts < 0, -1, np.where(roll_pct(ts) >= 80, 1, 0)), index=idx_all)
    sp = us10 - cn10
    d60 = (sp - sp.shift(60)) * 100
    s4 = pd.Series(np.where(d60 >= 25, -1, np.where(d60 <= -25, 1, 0)), index=idx_all)
    chg = (dx / dx.shift(60) - 1) * 100
    s5 = pd.Series(np.where(chg >= 3, -1, np.where(chg <= -3, 1, 0)), index=idx_all)
    s6 = pd.Series(low_good(roll_pct(real)), index=idx_all)   # 实际利率低 = 实际宽松

    base_score = 0.20 * s1 + 0.25 * s2 + 0.20 * s3 + 0.15 * s4 + 0.20 * s5
    # 加实际利率：0.15 权重，其余按比例缩到 0.85
    k = 0.85
    real_score = k * base_score + 0.15 * s6

    grow = idx("sz159915").resample("ME").last()
    div = idx("sh510880").resample("ME").last()
    grow.index = grow.index.to_period("M").to_timestamp("M")
    div.index = div.index.to_period("M").to_timestamp("M")
    f3g = (grow.shift(-3) / grow - 1) * 100
    f3d = (div.shift(-3) / div - 1) * 100
    rel3 = f3g - f3d

    hs = idx("sh000300").resample("ME").last()
    hs.index = hs.index.to_period("M").to_timestamp("M")
    fwd1 = (hs.shift(-1) / hs - 1) * 100

    bm = base_score.resample("ME").mean()
    rm = real_score.resample("ME").mean()
    df = pd.DataFrame({"base": bm, "real": rm, "rel3": rel3, "fwd1": fwd1}).dropna()
    print("样本 %d 月：%s -> %s" % (len(df), df.index[0].date(), df.index[-1].date()))
    print()
    print("== 对「成长−红利」未来 3 个月 ==")
    print("  原版   Spearman %+.3f" % df.base.corr(df.rel3, method="spearman"))
    print("  加实际 Spearman %+.3f" % df.real.corr(df.rel3, method="spearman"))
    print()
    print("== 对沪深300 下月 ==")
    print("  原版   Spearman %+.3f" % df.base.corr(df.fwd1, method="spearman"))
    print("  加实际 Spearman %+.3f" % df.real.corr(df.fwd1, method="spearman"))
    print()
    print("== 极宽松段（>=0.30）计数 ==")
    print("  原版 %d 个月，加实际 %d 个月" % ((df.base >= 0.30).sum(), (df.real >= 0.30).sum()))
    print("  两版重合 %d 个月" % (((df.base >= 0.30) & (df.real >= 0.30)).sum()))


if __name__ == "__main__":
    main()