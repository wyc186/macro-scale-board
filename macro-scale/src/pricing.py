# -*- coding: utf-8 -*-
"""政策定价：把 Polymarket 的 FOMC / CPI 市场读成宏观输入。

用途：
  1) T1 底座证据——"美联储政策路径"（替代 akshare 里 STALE 的政策利率）
  2) 仪表盘展示：市场隐含的加息/降息概率

用法：python pricing.py
"""
import json
import requests
import pandas as pd
from datetime import date

from config import OUT

H = {"User-Agent": "Mozilla/5.0", "Accept": "application/json"}
LOG = OUT / "policy_pricing.csv"


def _search(q, limit=6):
    r = requests.get("https://gamma-api.polymarket.com/public-search",
                     params={"q": q, "limit": limit}, headers=H, timeout=25)
    return r.json().get("events", [])


def next_fomc():
    """返回下一次 FOMC 的隐含分布：{cut35, hold, hike25, ...} 与期望变动(bp)。"""
    evs = [e for e in _search("Fed decision in", 10)
           if "Fed Decision" in (e.get("title") or "")]
    now = pd.Timestamp.now(tz="UTC")
    evs = [e for e in evs if e.get("endDate") and pd.Timestamp(e["endDate"]) > now]
    if not evs:
        return None
    e = min(evs, key=lambda x: pd.Timestamp(x["endDate"]))
    dist = {}
    for m in e.get("markets", []):
        lab = (m.get("groupItemTitle") or m.get("question") or "").strip()
        try:
            p = float(json.loads(m["outcomePrices"])[0])
        except Exception:
            continue
        if "decrease" in lab:
            bp = -50 if "50+" in lab else -25
        elif "increase" in lab:
            bp = 50 if "50+" in lab else 25
        elif "No change" in lab:
            bp = 0
        else:
            continue
        dist[lab] = p
    exp_bp = 0.0
    for k, p in dist.items():
        if "decrease" in k:
            bp = -50 if "50+" in k else -25
        elif "increase" in k:
            bp = 50 if "50+" in k else 25
        else:
            bp = 0
        exp_bp += p * bp
    return {"meeting_end": e["endDate"], "title": e["title"],
            "dist": {k: round(v, 4) for k, v in dist.items()},
            "expected_bp": round(exp_bp, 1),
            "vol24": e.get("volume24hr")}


def main():
    d = next_fomc()
    if not d:
        print("no fomc market")
        return
    print(json.dumps(d, ensure_ascii=False, indent=1))
    row = {"date": date.today(), "meeting": d["title"], "meeting_end": d["meeting_end"],
           "expected_bp": d["expected_bp"], "vol24": d["vol24"],
           **{f"p_{k.replace(' ', '_')}": v for k, v in d["dist"].items()}}
    df = pd.DataFrame([row])
    if LOG.exists():
        old = pd.read_csv(LOG)
        old = old[old["date"].astype(str) != str(date.today())]
        df = pd.concat([old, df], ignore_index=True)
    df.to_csv(LOG, index=False, encoding="utf-8-sig")
    print("saved", LOG)


if __name__ == "__main__":
    main()
