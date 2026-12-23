# -*- coding: utf-8 -*-
"""A 股股息率：实时取（重试 3 次）→ 失败回落缓存 → 都没有则返回 None。"""
import time
import pandas as pd
from config import RAW

CACHE = RAW / "gxl.pkl"


def get_gxl(symbol="上证A股", tries=3):
    """返回 (Series, asof, from_cache)。全失败且无缓存 → (None, None, False)。"""
    err = None
    for _ in range(tries):
        try:
            import akshare as ak
            d = ak.stock_a_gxl_lg(symbol=symbol)
            d["日期"] = pd.to_datetime(d["日期"])
            s = d.set_index("日期")["股息率"].astype(float).sort_index()
            s.to_frame("gxl").to_pickle(CACHE)
            return s, s.index[-1], False
        except Exception as e:
            err = e
            time.sleep(2)
    if CACHE.exists():
        s = pd.read_pickle(CACHE)["gxl"]
        print("[WARN] 股息率实时取数失败(%s)，使用缓存 %s" % (str(err)[:60], s.index[-1].date()), flush=True)
        return s, s.index[-1], True
    print("[ERROR] 股息率取数失败且无缓存: %s" % str(err)[:120], flush=True)
    return None, None, False