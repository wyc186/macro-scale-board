# -*- coding: utf-8 -*-
"""补录：用盘口历史算出决策时点(T-9h)的概率，再对照最终结果。

用于补历史、或在任务漏跑时回补。
用法：python backfill.py 2026-12-09
"""
import csv
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pandas as pd
import requests

H = {"User-Agent": "Mozilla/5.0", "Accept": "application/json"}
SERIES = {"SPX": 10383, "GOLD": 11307, "BTC": 41}
HL = Path(__file__).resolve().parents[3] / "hyperliquid"
OUT = HL / "outcomes.csv"


def get(u, **kw):
    return requests.get(u, headers=H, timeout=25, **kw).json()


def market_for(asset, date_str):
    """交易日 = 美东日期；结算在北京时间次日。已结算/未结算都要找。"""
    sid = SERIES[asset]
    for closed in ("true", "false"):
        evs = get("https://gamma-api.polymarket.com/events",
                  params={"series_id": sid, "closed": closed, "limit": 60,
                          "order": "endDate", "ascending": "false"})
        for e in evs:
            end = pd.Timestamp(e["endDate"])
            ny = end.tz_convert("America/New_York").strftime("%Y-%m-%d")
            bj_next = (end.tz_convert("Asia/Shanghai") - pd.Timedelta(hours=8)).strftime("%Y-%m-%d")
            if ny == date_str or bj_next == date_str:
                return e
    return None


def p_at(e, hours_before=9):
    m = e["markets"][0]
    tok = json.loads(m["clobTokenIds"])[0]
    st = int(pd.Timestamp(m["startDate"]).timestamp())
    en = int(pd.Timestamp(m["endDate"]).timestamp())
    h = get("https://clob.polymarket.com/prices-history",
            params={"market": tok, "startTs": st, "endTs": en, "fidelity": 1}).get("history", [])
    if not h:
        return None, None
    t = pd.to_datetime([x["t"] for x in h], unit="s", utc=True)
    s = pd.Series([x["p"] for x in h], index=t).sort_index()
    target = pd.Timestamp(m["endDate"]) - pd.Timedelta(hours=hours_before)
    i = s.index.get_indexer([target], method="nearest")[0]
    pr = m["outcomePrices"]
    pr = json.loads(pr) if isinstance(pr, str) else pr
    up = 1 if float(pr[0]) >= 0.99 else (0 if float(pr[1]) >= 0.99 else None)
    return float(s.iloc[i]), up


def main():
    dates = sys.argv[1:] or [datetime.now(timezone.utc).strftime("%Y-%m-%d")]
    rows = list(csv.DictReader(OUT.open(encoding="utf-8-sig"))) if OUT.exists() else []
    have = {(r["date"], r["asset"]) for r in rows}
    new = []
    for d in dates:
        for a in SERIES:
            if (d, a) in have:
                continue
            e = market_for(a, d)
            if not e:
                print(f"{d} {a}: 找不到盘口"); continue
            p, up = p_at(e)
            if p is None or up is None:
                print(f"{d} {a}: 未结算或取数失败"); continue
            side = 1 if p > 0.5 else -1
            new.append({"date": d, "asset": a, "p": round(p, 3), "actual_up": up, "side": side,
                        "hit": int((side == 1) == (up == 1)), "strength": round(abs(p - 0.5), 3),
                        "would_be": "long" if p >= 0.75 else ("short" if p <= 0.25 else "none")})
    if new:
        w = csv.DictWriter(OUT.open("a", newline="", encoding="utf-8-sig"),
                           fieldnames=["date", "asset", "p", "actual_up", "side", "hit", "strength", "would_be"])
        if not rows:
            w.writeheader()
        for n in new:
            w.writerow(n)
    print(json.dumps(new, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    main()
