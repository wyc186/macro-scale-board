# -*- coding: utf-8 -*-
"""Day3 快照：六架天平当期读数 + 分位 + 方向 + 校验层，输出 json/md。"""
import json
import sys
from datetime import date

import pandas as pd
import akshare as ak

from config import OUT, CACHE, RAW
from util import read_cache, write_cache, with_retry, staleness_days
import balances as B
import kp as KP
import pm_t6
import pricing


def newfund_3m():
    """偏股基金新发：月度募集份额，3 月滚动（亿份）。"""
    p = CACHE / "newfund.pkl"
    if p.exists():
        df = pd.read_pickle(p)
    else:
        raw = with_retry(lambda: ak.fund_new_found_em())
        raw["成立日期"] = pd.to_datetime(raw["成立日期"], errors="coerce")
        raw = raw.dropna(subset=["成立日期"])
        t = raw["基金类型"].astype(str)
        raw = raw[t.str.contains("股票|偏股")]
        raw["募集份额"] = pd.to_numeric(raw["募集份额"], errors="coerce")
        g = raw.groupby(raw["成立日期"].dt.to_period("M"))
        m = pd.DataFrame({
            "募集份额": g["募集份额"].sum(),
            "last_date": g["成立日期"].max(),
        })
        m = m.set_index("last_date")["募集份额"].to_frame()
        m["shares_3m"] = m["募集份额"].rolling(3).sum()
        m = m.dropna()
        df = m
        write_cache("newfund", df)
    return df


def main():
    bonds = read_cache("bonds")
    dxy = read_cache("dxy")["dxy"]
    margin = read_cache("margin")
    fut = read_cache("futures")
    idx = read_cache("index")
    pe = read_cache("pe300")
    pb = read_cache("all_pb")
    flow = read_cache("etf_flow")
    nf = newfund_3m()

    # 宽度数据源（乐咕乐股）间歇性返回非 JSON；失败则用上次缓存，避免整条快照挂掉
    try:
        width = with_retry(lambda: ak.stock_a_high_low_statistics(symbol="all"))
        width["date"] = pd.to_datetime(width["date"])
        width = width.set_index("date").sort_index()
        width.to_pickle(RAW / "width.pkl")
    except Exception as e:
        wp = RAW / "width.pkl"
        print("[WARN] 市场宽度取数失败: %s" % str(e)[:80], flush=True)
        if wp.exists():
            width = pd.read_pickle(wp)
            print("[WARN] 用缓存宽度，日期 %s" % width.index[-1].date(), flush=True)
        else:
            width = pd.DataFrame(columns=["high20", "low20"])

    try:
        policy = pricing.next_fomc()
    except Exception as e:
        policy = {"error": str(e)[:80]}

    # 象限置信度（强度 × 跨资产一致性 → 条件命中率）
    try:
        import quadrant_score
        quad = quadrant_score.today()
    except Exception as e:
        quad = {"valid": False, "error": str(e)[:80]}

    res = [B.t1(bonds, dxy, policy), B.t3(margin), B.t5(fut),
           B.t4(flow, margin, nf), B.t2(pe, pb, bonds["cn10"])]

    # T6 全球定价（2026-12-18 用户定：六架全部进共振）
    try:
        t6 = pm_t6.t6()
        div = pm_t6.divergence()
    except Exception as e:
        t6, div = {"id": "T6", "error": str(e)[:80]}, None
    _t6v = {"id": "T6", "score": t6.get("score"), "direction": t6.get("direction"),
            "confidence": t6.get("confidence", "低"), "layer": "direction"}
    comp = B.composite(res + [_t6v])
    val = KP.build()
    # as_of = 快照生成日（各源滞后不同，逐项在子信号里标 last_date）
    out = {"as_of": date.today().isoformat(), "generated": date.today().isoformat(),
           "balances": res, "composite": comp, "validation": val,
           "global_pricing": t6, "divergence": div, "policy_pricing": policy,
           "quadrant": quad}
    OUT.mkdir(exist_ok=True)
    (OUT / f"snapshot_{date.today():%Y%m%d}.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=2, default=str), encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False, indent=2, default=str))
    return out


if __name__ == "__main__":
    main()