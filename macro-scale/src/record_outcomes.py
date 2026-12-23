# -*- coding: utf-8 -*-
"""对账：把每次决策时的盘口概率，与该市场最终结算结果对照。

不管有没有交易，每天都记。这样才能分清"没信号"与"信号错了"。

产出：hyperliquid/outcomes.csv
     每行 = 一次决策：日期/标的/p/当日实际方向/是否命中/若按 p 方向做的收益
"""
import csv
import sys
from pathlib import Path

import requests

H = {"User-Agent": "Mozilla/5.0", "Accept": "application/json"}
HL = Path(__file__).resolve().parents[3] / "hyperliquid"
HIST = HL / "signals_history.csv"
OUT = HL / "outcomes.csv"


def resolved(slug, end):
    """返回 1（涨）/0（跌）/None（未结算）。"""
    try:
        r = requests.get("https://gamma-api.polymarket.com/events",
                         params={"slug": slug}, headers=H, timeout=20).json()
        if not r:
            return None
        m = r[0]["markets"][0]
        pr = m.get("outcomePrices")
        if isinstance(pr, str):
            import json
            pr = json.loads(pr)
        a, b = float(pr[0]), float(pr[1])
        if a >= 0.99:
            return 1
        if b >= 0.99:
            return 0
        return None
    except Exception:
        return None


def main():
    if not HIST.exists():
        print("no signals_history.csv yet")
        return
    rows = list(csv.DictReader(HIST.open(encoding="utf-8-sig")))
    done = set()
    if OUT.exists():
        for r in csv.DictReader(OUT.open(encoding="utf-8-sig")):
            done.add((r["date"], r["asset"]))

    new = []
    for r in rows:
        key = (r["date"], r["asset"])
        if key in done:
            continue
        y = resolved(r.get("slug"), r.get("end"))
        if y is None:
            continue
        p = float(r["p"])
        side = 1 if p > 0.5 else -1
        hit = int((side == 1) == (y == 1))
        new.append({"date": r["date"], "asset": r["asset"], "p": p,
                    "actual_up": y, "side": side, "hit": hit,
                    "strength": round(abs(p - 0.5), 3),
                    "would_be": "long" if p >= 0.75 else ("short" if p <= 0.25 else "none")})

    if new:
        write_header = not OUT.exists()
        with OUT.open("a", newline="", encoding="utf-8-sig") as f:
            w = csv.DictWriter(f, fieldnames=["date", "asset", "p", "actual_up", "side", "hit", "strength", "would_be"])
            if write_header:
                w.writeheader()
            for n in new:
                w.writerow(n)

    allrows = list(csv.DictReader(OUT.open(encoding="utf-8-sig"))) if OUT.exists() else []
    print(f"本次新增 {len(new)} 条，累计 {len(allrows)} 条")
    if allrows:
        print(f"{'日期':12s}{'标的':6s}{'p':>6s}{'实际':>6s}{'命中':>6s}{'强度':>6s}")
        for r in allrows[-12:]:
            print(f"{r['date']:12s}{r['asset']:6s}{float(r['p']):6.2f}"
                  f"{'涨' if r['actual_up']=='1' else '跌':>6s}"
                  f"{'✓' if r['hit']=='1' else '✗':>6s}{float(r['strength']):6.2f}")
        hits = sum(1 for r in allrows if r["hit"] == "1")
        strong = [r for r in allrows if float(r["strength"]) >= 0.25]
        weak = [r for r in allrows if float(r["strength"]) < 0.25]
        sh = sum(1 for r in strong if r["hit"] == "1")
        wh = sum(1 for r in weak if r["hit"] == "1")
        print("\n—— 两个口径，别混在一起看 ——")
        if strong:
            print(f"主口径｜强信号(>=25pp) {sh}/{len(strong)} = {sh/len(strong)*100:.1f}%"
                  f"   ← 这才是「我们的交易信号」")
        if weak:
            print(f"副口径｜弱信号(<25pp)  {wh}/{len(weak)} = {wh/len(weak)*100:.1f}%"
                  f"   ← 盘口校准度，理论上该接近 50%")
        print(f"全部（含弱，仅作参考）  {hits}/{len(allrows)} = {hits/len(allrows)*100:.1f}%")


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    main()
