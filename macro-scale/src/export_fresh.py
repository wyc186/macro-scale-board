# -*- coding: utf-8 -*-
"""导出各数据源的最新日期，供看板显示"数据截至"。"""
import sys, json
try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass
from datetime import date
from pathlib import Path
import pandas as pd
from config import CACHE, RAW
OUT = Path(__file__).resolve().parents[1] / "outputs"
KP = OUT / "kp"


def last_date(p):
    try:
        d = pd.read_pickle(p)
        return pd.Timestamp(d.index[-1])
    except Exception:
        return None


def main():
    today = pd.Timestamp(date.today())
    items = []
    srcs = [("债券", CACHE / "bonds.pkl"), ("美元", CACHE / "dxy.pkl"),
            ("两融", CACHE / "margin.pkl"), ("期货", CACHE / "futures.pkl"),
            ("指数", CACHE / "index.pkl"), ("估值", CACHE / "pe300.pkl"),
            ("市净率", CACHE / "all_pb.pkl"), ("ETF 份额", CACHE / "etf_flow.pkl"),
            ("宽度", RAW / "width.pkl")]
    for name, p in srcs:
        d = last_date(p)
        if d is None:
            items.append({"name": name, "date": None, "days": None, "stale": True})
            continue
        days = int((today - d.normalize()).days)
        items.append({"name": name, "date": d.strftime("%m-%d"), "days": days,
                      "stale": days > 3})
    # 股息率（每次导出实时取，记录最后日期）
    try:
        from gxl import get_gxl
        _s, _a, _c = get_gxl()
        gd = pd.to_datetime(_s.index[-1]) if _s is not None else None
        if gd is None:
            raise RuntimeError("no dividend data")
        days = int((today - gd.normalize()).days)
        items.append({"name": "股息率", "date": gd.strftime("%m-%d"), "days": days, "stale": days > 3})
    except Exception as e:
        items.append({"name": "股息率", "date": None, "days": None, "stale": True})
    # 盘口（T6）：events.pkl 是历史缓存，可能很旧；实际交易用的是实时查询，
    # 所以用 signals_history.csv 里最近一次记录的 end 日期代表"盘口数据截至"
    try:
        import csv as _csv
        p = OUT.parents[2] / "hyperliquid" / "signals_history.csv"
        ends = []
        with open(p, encoding="utf-8-sig") as f:
            for row in _csv.DictReader(f):
                if row.get("end"):
                    ends.append(row["end"])
        ed = pd.to_datetime(max(ends)).tz_localize(None)
        days = int((today - ed.normalize()).days)
        items.append({"name": "盘口", "date": ed.strftime("%m-%d"), "days": days, "stale": days > 2})
    except Exception:
        items.append({"name": "盘口", "date": None, "days": None, "stale": True})
    out = {"as_of": today.strftime("%Y-%m-%d"), "items": items}
    (KP / "fresh.json").write_text(json.dumps(out, ensure_ascii=False), encoding="utf-8")
    print(" ".join("%s:%s%s" % (i["name"], i["date"], "!" if i["stale"] else "") for i in items))


if __name__ == "__main__":
    main()