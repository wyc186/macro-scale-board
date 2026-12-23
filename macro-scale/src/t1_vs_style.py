# -*- coding: utf-8 -*-
"""T1 vs 风格：红利/成长 相对表现。"""
import sys, json
try: sys.stdout.reconfigure(encoding="utf-8")
except: pass
import numpy as np, pandas as pd, akshare as ak
from pathlib import Path
OUT = Path(__file__).resolve().parents[1] / "outputs"


def idx(sym):
    h = ak.stock_zh_index_daily(symbol=sym)
    h["date"] = pd.to_datetime(h["date"])
    return h.set_index("date")["close"].astype(float).sort_index()


def main():
    sc = json.loads((OUT / "kp" / "t1_score.json").read_text(encoding="utf-8"))
    d = pd.Series({pd.Timestamp(a): v for a, v in sc["series"][2]["data"]}).sort_index()
    t1m = d.resample("ME").mean()

    pairs = [("中证红利", "sh000922", "创业板指", "sz399006"),
             ("上证红利ETF", "sh510880", "创业板ETF", "sz159915")]
    for n1, s1, n2, s2 in pairs:
        try:
            a, b = idx(s1), idx(s2)
        except Exception as e:
            print("skip", n1, str(e)[:50]); continue
        m = pd.DataFrame({n1: a, n2: b}).dropna()
        m = m[m.index >= "2013-01-01"]
        ratio = (m[n1] / m[n2])
        rm = ratio.resample("ME").last()
        rm.index = rm.index.to_period("M").to_timestamp("M")
        f1 = (rm.shift(-1) / rm - 1) * 100
        f3 = (rm.shift(-3) / rm - 1) * 100
        df = pd.DataFrame({"T1": t1m, "f1": f1, "f3": f3}).dropna()
        if len(df) < 40:
            print(n1, "样本不足", len(df)); continue
        print("== %s / %s（%d 个月）==" % (n1, n2, len(df)))
        print("  T1 vs 未来1月相对收益: %+.3f (Pearson) %+.3f (Spearman)" %
              (df.T1.corr(df.f1), df.T1.corr(df.f1, method="spearman")))
        print("  T1 vs 未来3月相对收益: %+.3f (Pearson) %+.3f (Spearman)" %
              (df.T1.corr(df.f3), df.T1.corr(df.f3, method="spearman")))
        df["bin"] = pd.cut(df.T1, [-1, -0.3, -0.1, 0.1, 0.3, 1], labels=["≤-.3","-.3~-.1","-.1~.1",".1~.3","≥.3"])
        t = df.groupby("bin", observed=True).agg(n=("f1","size"),
            未来1月=("f1", lambda s: round(s.mean(),2)),
            未来3月=("f3", lambda s: round(s.mean(),2)))
        print(t.to_string())
        print()


if __name__ == "__main__":
    main()