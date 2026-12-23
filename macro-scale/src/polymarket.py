# -*- coding: utf-8 -*-
"""Polymarket 另类因子：多资产每日 Up/Down 盘口。

series：
  SPX  10383   NDX  10381   GOLD 11307
  BTC  41      ETH  40      SOL  10086

每个盘口取三个观察点（都以"结算时刻 T"为锚，避免时区错位）：
  p_first  盘口开出的第一个报价
  p_dec    T−9h（对应标普的北京 20:00 / 盘前）
  p_late   T−1h（对照：信息几乎完全释放）

用法：
  python polymarket.py pull       # 拉全部 series 的盘口清单
  python polymarket.py history    # 拉概率时间序列
  python polymarket.py build      # 生成每日面板
  python polymarket.py analyze    # 跨资产对比
"""
import json
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

import numpy as np
import pandas as pd
import requests

from config import RAW

PM = RAW / "polymarket"
PM.mkdir(parents=True, exist_ok=True)

SERIES = {"SPX": 10383, "NDX": 10381, "GOLD": 11307,
          "BTC": 41, "ETH": 40, "SOL": 10086}
H = {"User-Agent": "Mozilla/5.0", "Accept": "application/json"}
PAGES = 8          # 每 series 最多 8*50=400 个盘口


def get(url, **kw):
    for _ in range(3):
        try:
            r = requests.get(url, headers=H, timeout=25, **kw)
            if r.status_code == 200:
                return r.json()
        except Exception:
            time.sleep(1)
    return None


def fetch_events(series_id, pages=PAGES):
    out = []
    for i in range(pages):
        arr = get("https://gamma-api.polymarket.com/events",
                  params={"series_id": series_id, "closed": "true", "limit": 50,
                          "offset": i * 50, "order": "endDate", "ascending": "false"})
        if not arr:
            break
        out += arr
        time.sleep(0.15)
    return out


def fetch_history(token, start=None, end=None, fidelity=60):
    params = {"market": token, "fidelity": fidelity}
    if start is not None:
        params["startTs"] = int(pd.Timestamp(start).timestamp())
    if end is not None:
        params["endTs"] = int(pd.Timestamp(end).timestamp())
    j = get("https://clob.polymarket.com/prices-history", params=params)
    return (j or {}).get("history", [])


def pull():
    for key, sid in SERIES.items():
        evs = fetch_events(sid)
        rows = []
        for e in evs:
            for m in e.get("markets", []):
                try:
                    tok = json.loads(m["clobTokenIds"])
                    outs = json.loads(m["outcomes"])
                    pr = json.loads(m["outcomePrices"])
                except Exception:
                    continue
                if len(tok) < 2:
                    continue
                rows.append({"event": e.get("title"), "end": m.get("endDate"),
                             "start": m.get("startDate"), "volume": m.get("volume"),
                             "liquidity": m.get("liquidity"), "outcomes": outs,
                             "final": pr, "tok_up": tok[0], "tok_down": tok[1]})
        df = pd.DataFrame(rows)
        df.to_pickle(PM / f"{key}_events.pkl")
        print(f"{key}: events={len(evs)} markets={len(df)} "
              f"{df['end'].min() if len(df) else '-'} -> {df['end'].max() if len(df) else '-'}", flush=True)


def history_job(key):
    df = pd.read_pickle(PM / f"{key}_events.pkl")
    out = {}
    def one(t, s, e):
        return t, fetch_history(t, s, e)
    with ThreadPoolExecutor(max_workers=8) as ex:
        futs = [ex.submit(one, r["tok_up"], r["start"], r["end"]) for _, r in df.iterrows()]
        n = 0
        for f in as_completed(futs):
            try:
                t, h = f.result()
                out[t] = h
            except Exception:
                pass
            n += 1
            if n % 100 == 0:
                print(f"  {key} {n}/{len(futs)}", flush=True)
    pd.to_pickle(out, PM / f"{key}_history.pkl")
    print(f"{key}: history {len(out)} saved", flush=True)


def history_all():
    for key in SERIES:
        history_job(key)


def build():
    panel = []
    for key in SERIES:
        ep = PM / f"{key}_events.pkl"
        hp = PM / f"{key}_history.pkl"
        if not ep.exists() or not hp.exists():
            continue
        df = pd.read_pickle(ep)
        hist = pd.read_pickle(hp)
        rows = []
        for _, r in df.iterrows():
            h = hist.get(r["tok_up"]) or []
            if len(h) < 3:
                continue
            ts = pd.to_datetime([x["t"] for x in h], unit="s", utc=True).tz_convert("Asia/Shanghai")
            s = pd.Series([x["p"] for x in h], index=ts).sort_index()
            T = pd.Timestamp(r["end"])
            def at(hours_before):
                t = (T - pd.Timedelta(hours=hours_before)).tz_convert("Asia/Shanghai")
                i = s.index.get_indexer([t], method="nearest")[0]
                return float(s.iloc[i])
            rows.append({"asset": key, "resolve": T, "date": T.tz_convert("America/New_York").date(),
                         "p_first": float(s.iloc[0]), "p_dec": at(9), "p_late": at(1),
                         "volume": pd.to_numeric(r["volume"], errors="coerce"),
                         "realized_up": 1.0 if float(r["final"][0]) >= 0.5 else 0.0})
        d = pd.DataFrame(rows).drop_duplicates(subset=["date"]).sort_values("date")
        panel.append(d)
        print(f"{key}: {len(d)} days {d['date'].min() if len(d) else '-'} -> {d['date'].max() if len(d) else '-'}")
    if panel:
        allp = pd.concat(panel, ignore_index=True)
        allp.to_pickle(PM / "panel.pkl")
        print("total rows", len(allp))


def analyze():
    p = PM / "panel.pkl"
    if not p.exists():
        print("no panel")
        return
    d = pd.read_pickle(p).dropna(subset=["p_dec", "realized_up"])
    print(f"{'资产':6s} {'n':>4s} {'基准上涨':>8s} {'盘前命中':>8s} {'盘后命中':>8s} {'corr':>6s}")
    for key, g in d.groupby("asset"):
        base = g["realized_up"].mean() * 100
        hit = ((g["p_dec"] > .5) == (g["realized_up"] == 1)).mean() * 100
        hit_late = ((g["p_late"] > .5) == (g["realized_up"] == 1)).mean() * 100
        corr = g["p_dec"].corr(g["realized_up"])
        print(f"{key:6s} {len(g):4d} {base:7.1f}% {hit:7.1f}% {hit_late:7.1f}% {corr:6.2f}")

    print()
    print("== 按强度分层（跨资产合计）==")
    d = d.copy()
    d["strength"] = (d["p_dec"] - .5).abs()
    d["sq"] = pd.cut(d["strength"], [0, .05, .15, .25, .5])
    print(d.groupby("sq", observed=True).apply(
        lambda g: pd.Series({"n": len(g),
                             "命中%": round(((g["p_dec"] > .5) == (g["realized_up"] == 1)).mean() * 100, 1),
                             "隐含%": round(g["p_dec"].mean() * 100, 1),
                             "实际%": round(g["realized_up"].mean() * 100, 1)}),
        include_groups=False).to_string())

    print()
    print("== 各资产 |p-.5|>0.25 的分层命中 ==")
    for key, g in d.groupby("asset"):
        ext = g[g["strength"] > .25]
        mid = g[(g["strength"] > .05) & (g["strength"] <= .15)]
        f = lambda x: round(((x["p_dec"] > .5) == (x["realized_up"] == 1)).mean() * 100, 1) if len(x) else np.nan
        print(f"{key:6s} 强信号 n={len(ext):4d} 命中={f(ext):5.1f}%   中段 n={len(mid):4d} 命中={f(mid):5.1f}%")

    print()
    print("== 校准（跨资产）==")
    d["b"] = pd.cut(d["p_dec"], [0, .3, .4, .5, .6, .7, 1])
    print(d.groupby("b", observed=True).apply(
        lambda g: pd.Series({"n": len(g), "隐含%": round(g["p_dec"].mean() * 100, 1),
                             "实际%": round(g["realized_up"].mean() * 100, 1)}),
        include_groups=False).to_string())


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "pull"
    {"pull": pull, "history": history_all, "build": build, "analyze": analyze}[cmd]()
