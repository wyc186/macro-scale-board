# -*- coding: utf-8 -*-
"""通用工具：缓存、分位、日期。"""
import json
import time
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

from config import RAW, CACHE


def pct_of(value: float, hist: pd.Series) -> float:
    """RULES §1：P = 100*(#<=v - 0.5*#==v)/n"""
    h = hist.dropna().values
    n = len(h)
    if n == 0:
        return float("nan")
    return float(100.0 * ((h <= value).sum() - 0.5 * (h == value).sum()) / n)


def latest_pct(s: pd.Series, window: int, min_n: int) -> dict:
    """对序列末端取滚动分位。返回 {value, pct, n}；样本不足 min_n 时 pct=None。"""
    s = s.dropna()
    if len(s) == 0:
        return {"value": None, "pct": None, "n": 0, "last_date": None}
    v = float(s.iloc[-1])
    h = s.iloc[-window:]
    n = len(h)
    p = pct_of(v, h) if n >= min_n else None
    return {"value": v, "pct": p, "n": int(n), "last_date": str(s.index[-1].date())}


def pct_low_good(p, lo=20, hi=80):
    """分位三档：低分位 = +1（如利率低 = 宽松）。"""
    if p is None:
        return 0
    return 1 if p <= lo else (-1 if p >= hi else 0)


def pct_high_good(p, lo=20, hi=80):
    """分位三档：高分位 = +1（如盈利强 = 风险偏好）。"""
    if p is None:
        return 0
    return 1 if p >= hi else (-1 if p <= lo else 0)


def score_threshold(value, up, down, direction=1):
    """绝对阈值三档：value>=up -> +1*direction；<=down -> -1*direction。"""
    if value is None:
        return 0
    if value >= up:
        return 1 * direction
    if value <= down:
        return -1 * direction
    return 0


def read_cache(name: str):
    p = CACHE / f"{name}.pkl"
    if p.exists():
        return pd.read_pickle(p)
    return None


def write_cache(name: str, df: pd.DataFrame):
    df.to_pickle(CACHE / f"{name}.pkl")


def with_retry(fn, tries=3, sleep=1.0):
    last = None
    for i in range(tries):
        try:
            return fn()
        except Exception as e:  # noqa
            last = e
            time.sleep(sleep * (i + 1))
    raise last


def staleness_days(last_date: str) -> int:
    d = pd.Timestamp(last_date).date()
    return (date.today() - d).days


def json_dump(obj, path: Path):
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2, default=str), encoding="utf-8")
