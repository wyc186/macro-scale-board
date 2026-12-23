# -*- coding: utf-8 -*-
"""T4 假设检验：融资余额在「科技」与「红利」之间的分布，是否预示指数方向/风格切换。

分类（按代码前缀，粗但可解释）：
  科技 = 300/301/688/689（创业板+科创板）
  主板 = 600/601/603/605
  其他 = 002 等
"""
import sys, time
try: sys.stdout.reconfigure(encoding="utf-8")
except: pass
import akshare as ak, pandas as pd, numpy as np
from pathlib import Path

CACHE = Path("../data/raw/margin_detail.pkl")


def bucket(code):
    c = str(code)
    if c[:3] in ("300", "301", "688", "689"):
        return "tech"
    if c[:3] in ("600", "601", "603", "605"):
        return "main"
    return "other"


def fetch_day(d):
    rows = []
    for fn in (ak.stock_margin_detail_sse, ak.stock_margin_detail_szse):
        try:
            x = fn(date=d)
            code_col = "标的证券代码" if "标的证券代码" in x.columns else "证券代码"
            bal_col = "融资余额"
            x = x[[code_col, bal_col]].copy()
            x.columns = ["code", "bal"]
            rows.append(x)
        except Exception:
            pass
        time.sleep(0.3)
    if not rows:
        return None
    x = pd.concat(rows)
    x["bucket"] = x.code.map(bucket)
    g = x.groupby("bucket").bal.sum()
    return {"date": d, "tech": g.get("tech", 0), "main": g.get("main", 0), "other": g.get("other", 0)}


def main():
    if CACHE.exists():
        df = pd.read_pickle(CACHE)
    else:
        h = ak.stock_zh_index_daily(symbol="sh000300")
        h["date"] = pd.to_datetime(h["date"])
        days = h.set_index("date").index
        # 季度末交易日
        q = pd.Series(days, index=days).groupby([days.year, days.quarter]).max().values
        q = [pd.Timestamp(x) for x in q if pd.Timestamp(x) >= pd.Timestamp("2019-01-01")]
        out = []
        for t in q:
            d = t.strftime("%Y%m%d")
            r = fetch_day(d)
            if r:
                out.append(r)
            print("  %s ok" % d, flush=True)
        df = pd.DataFrame(out)
        df.to_pickle(CACHE)
    df["date"] = pd.to_datetime(df.date)
    df = df.set_index("date").sort_index()
    df["total"] = df.tech + df.main + df.other
    df["tech_share"] = df.tech / df.total
    print("样本 %d 个季度：%s -> %s" % (len(df), df.index[0].date(), df.index[-1].date()))
    print(df[["tech", "main", "tech_share"]].tail(6).round(3).to_string())


if __name__ == "__main__":
    main()