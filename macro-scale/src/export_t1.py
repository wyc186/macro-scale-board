# -*- coding: utf-8 -*-
"""从最新快照自动生成 T1 的贡献条数据（不再写死）。"""
import sys, json, glob
try: sys.stdout.reconfigure(encoding="utf-8")
except: pass
import pandas as pd
from pathlib import Path
from config import CACHE, RAW

OUT = Path(__file__).resolve().parents[1] / "outputs"


def pack(s):
    s = s.dropna()
    return [[d.strftime("%Y-%m-%d"), round(float(v), 4)] for d, v in s.items()]


def main():
    snap = json.load(open(sorted(glob.glob(str(OUT / "snapshot_*.json")))[-1], encoding="utf-8"))
    t1 = [b for b in snap["balances"] if b["id"] == "T1"][0]

    b = pd.read_pickle(RAW / "bonds_wide.pkl")
    dxy = pd.read_pickle(CACHE / "dxy.pkl")["dxy"]
    me = b.resample("ME").last()
    dx = dxy.resample("ME").last()
    series_map = {
        "中国10Y": me.cn10,
        "美债2Y突破(20日通道)": me.us2,
        "美债2s10s": (me.us10 - me.us2),
        "中美10Y利差60日变化": (me.us10 - me.cn10).diff(3) * 100,
        "美元指数60日变化": dx.pct_change(3) * 100,
    }
    wsum = sum(s["weight"] for s in t1["subs"])
    parts = []
    for s in t1["subs"]:
        w = s["weight"] / wsum
        parts.append({"name": s["name"].replace("(20日通道)", ""),
                      "contrib": round(s["score"] * w, 3),
                      "score": s["score"], "weight": round(w, 2),
                      "series": pack(series_map.get(s["name"], pd.Series(dtype=float)))})

    p = OUT / "kp" / "series.json"
    data = json.loads(p.read_text(encoding="utf-8"))
    dates = [s.get("last_date") for s in t1["subs"] if s.get("last_date")]
    asof = min(dates) if dates else None
    data["T1"] = {"unit": "", "breakdown": parts, "total": t1["score"], "asof": asof}
    p.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    print("T1 总分", t1["score"], "| 分项：")
    for x in parts:
        print("  %-20s 分 %+0.3f × 权 %.2f = %+0.3f" % (x["name"], x["score"], x["weight"], x["contrib"]))


if __name__ == "__main__":
    main()