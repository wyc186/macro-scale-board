# -*- coding: utf-8 -*-
"""多资产盘口实时快照 + 历史档位映射。

对每个品种：
  1) 找今天（或最近一个未结算）的 Up/Down 盘口，读当前概率与日内路径
  2) 取该品种历史上 p_dec 落在当前概率 ±5pp 内的样本，算上涨率/平均收益/平均振幅
  3) 输出结论表

价格源：SPX/NDX=sina；GOLD=Yahoo GC=F；BTC/ETH/SOL=Binance（按结算小时取样）
"""
import json
import sys
from datetime import date

import numpy as np
import pandas as pd
import requests

from config import RAW, OUT

H = {"User-Agent": "Mozilla/5.0", "Accept": "application/json"}
PM = RAW / "polymarket"
SERIES = {"SPX": 10383, "NDX": 10381, "GOLD": 11307, "BTC": 41, "ETH": 40, "SOL": 10086}
BINANCE = {"BTC": "BTCUSDT", "ETH": "ETHUSDT", "SOL": "SOLUSDT"}


def get(url, **kw):
    return requests.get(url, headers=H, timeout=25, **kw)


# ---------- 实时盘口 ----------
def live_market(key):
    sid = SERIES[key]
    r = get("https://gamma-api.polymarket.com/events",
            params={"series_id": sid, "closed": "false", "limit": 5,
                    "order": "endDate", "ascending": "true"})
    evs = r.json()
    if not evs:
        return None
    e = evs[0]
    m = e["markets"][0]
    tok = json.loads(m["clobTokenIds"])[0]
    pr = json.loads(m["outcomePrices"])
    st = int(pd.Timestamp(m["startDate"]).timestamp())
    en = int(pd.Timestamp(m["endDate"]).timestamp())
    h = get("https://clob.polymarket.com/prices-history",
            params={"market": tok, "startTs": st, "endTs": int(pd.Timestamp.now().timestamp()),
                    "fidelity": 1}).json().get("history", [])
    s = pd.Series([x["p"] for x in h],
                  index=pd.to_datetime([x["t"] for x in h], unit="s", utc=True)).sort_index()
    return {"title": e["title"], "end": e["endDate"], "p": float(pr[0]), "slug": e.get("slug"),
            "vol24": m.get("volume24hr"), "spread": m.get("spread"),
            "path": s, "first": float(s.iloc[0]) if len(s) else None,
            "min": float(s.min()) if len(s) else None,
            "max": float(s.max()) if len(s) else None,
            "vol": float(s.std()) if len(s) > 2 else None,
            "chg6h": float(s.iloc[-1] - s.iloc[-361]) if len(s) > 361 else None}


# ---------- 价格 ----------
def price_series(key):
    if key in ("SPX", "NDX"):
        code = {"SPX": ".INX", "NDX": ".NDX"}[key]
        t = get(f"https://stock.finance.sina.com.cn/usstock/api/jsonp.php/x/US_MinKService.getDailyK?symbol={code}").text
        return None
    return None


def daily_returns(key):
    """按结算时点对齐的日收益（%）。"""
    try:
        if key in ("SPX", "NDX"):
            import akshare as ak
            code = {"SPX": ".INX", "NDX": ".NDX"}[key]
            df = ak.index_us_stock_sina(symbol=code)
            df["date"] = pd.to_datetime(df["date"])
            s = df.set_index("date")["close"]
            r = s.pct_change() * 100
            r.index = r.index.date
            return r
        if key == "GOLD":
            j = get("https://query1.finance.yahoo.com/v8/finance/chart/GC=F?range=2y&interval=1d").json()
            res = j["chart"]["result"][0]
            ts = pd.to_datetime(res["timestamp"], unit="s", utc=True)
            s = pd.Series(res["indicators"]["quote"][0]["close"], index=ts)
            r = s.pct_change() * 100
            r.index = r.index.date
            return r
        if key in BINANCE:
            j = get(f"https://api.binance.com/api/v3/klines?symbol={BINANCE[key]}&interval=1h&limit=1000").json()
            df = pd.DataFrame(j, columns=["t", "o", "h", "l", "c", "v", "ct", "qv", "n", "tb", "tq", "ig"])
            ts = pd.to_datetime(df["t"].astype(float), unit="ms", utc=True)
            s = pd.Series(df["c"].astype(float).values, index=ts)
            s17 = s[s.index.hour == 17]           # 结算时点 17:00 UTC
            r = s17.pct_change() * 100
            r.index = r.index.date
            return r
    except Exception as ex:
        print(f"  price fail {key}: {str(ex)[:60]}")
    return None


def band_of(p):
    s = abs(p - 0.5)
    if s < 0.10:
        return "<10pp"
    if s < 0.20:
        return "10-20pp"
    if s < 0.35:
        return "20-35pp"
    return "35pp+"


def band_stats(panel, key, p, rets):
    hist = panel[panel.asset == key].copy()
    hist["strength"] = (hist.p_dec - 0.5).abs()
    b = band_of(p)
    lo, hi = {"<10pp": (0, 0.10), "10-20pp": (0.10, 0.20),
              "20-35pp": (0.20, 0.35), "35pp+": (0.35, 0.5)}[b]
    sub = hist[(hist.strength >= lo) & (hist.strength < hi)].copy()
    # 只取与当前信号同一侧的历史样本（p>0.5 看涨 / p<0.5 看跌）
    side = sub[sub.p_dec > 0.5] if p > 0.5 else sub[sub.p_dec < 0.5]
    if rets is not None and len(side):
        side["ret"] = side["date"].map(rets)
        side = side.dropna(subset=["ret"])
        side["signed"] = side["ret"] if p > 0.5 else -side["ret"]
        side["win"] = (side.realized_up == 1) if p > 0.5 else (side.realized_up == 0)
    n = len(side)
    return {"band": b, "n": n,
            "win": side["win"].mean() * 100 if n else np.nan,
            "mean_ret": side["signed"].mean() if n else np.nan,
            "mean_abs": side["ret"].abs().mean() if n else np.nan}


def main():
    panel = pd.read_pickle(PM / "path2.pkl")
    out = []
    for key in SERIES:
        try:
            lm = live_market(key)
        except Exception:
            lm = None
        if not lm:
            out.append({"asset": key, "event": "无未结算盘口", "p_up": np.nan})
            continue
        rets = daily_returns(key)
        st = band_stats(panel, key, lm["p"], rets)
        out.append({"asset": key, "event": lm["title"][:34], "p_up": round(lm["p"], 3),
                    "drift": round(lm["p"] - lm["first"], 3) if lm["first"] is not None else np.nan,
                    "path_vol": round(lm["vol"], 3) if lm["vol"] else np.nan,
                    "chg6h": round(lm["chg6h"], 3) if lm["chg6h"] is not None else np.nan,
                    "band": st["band"], "band_n": st["n"],
                    "band_win": round(st["win"], 1) if st["n"] else np.nan,
                    "mean_ret": round(st["mean_ret"], 3) if st["n"] else np.nan,
                    "mean_abs": round(st["mean_abs"], 3) if st["n"] else np.nan,
                    "vol24": round(float(lm["vol24"]), 0) if lm["vol24"] else np.nan,
                    "end": lm["end"]})
    d = pd.DataFrame(out)
    d.to_csv(OUT / "pm_live.csv", index=False, encoding="utf-8-sig")
    pd.set_option("display.width", 240)
    print(d.to_string(index=False))


if __name__ == "__main__":
    main()
