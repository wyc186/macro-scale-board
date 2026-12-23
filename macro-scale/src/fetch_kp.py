# -*- coding: utf-8 -*-
"""每日抓 KP research 的「商品情绪指标」原始数据（不加工），落盘+合并历史。"""
import sys, json, urllib.request
try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass
import pandas as pd
from pathlib import Path
from config import RAW

KP_DIR = Path(__file__).resolve().parents[2] / "kp_site"
URL = "https://kp-research.cn/research-content/research-workbench/commodity/sentiment-chart-data.json"
STORE = RAW / "kp_sent"
STORE.mkdir(parents=True, exist_ok=True)


def cookies():
    out = []
    p = KP_DIR / "session.json"
    for line in p.read_text(encoding="utf-8").splitlines():
        if line.startswith("#") or not line.strip():
            continue
        parts = line.rstrip("\n").split("\t")
        if len(parts) >= 7:
            out.append(parts[5] + "=" + parts[6])
    return "; ".join(out)


def main():
    req = urllib.request.Request(URL, headers={
        "User-Agent": "Mozilla/5.0", "Cookie": cookies(),
        "Referer": "https://kp-research.cn/"})
    raw = urllib.request.urlopen(req, timeout=60).read().decode("utf-8", "replace")
    d = json.loads(raw)
    rows = d["values"]
    last = rows[-1]
    day = last[0]
    (STORE / ("raw_%s.json" % day)).write_text(raw, encoding="utf-8")
    (STORE / "raw_latest.json").write_text(raw, encoding="utf-8")
    df = pd.DataFrame(rows, columns=["date", "sent", "cta", "macro", "nh"])
    df["date"] = pd.to_datetime(df["date"])
    p = STORE / "panel.pkl"
    if p.exists():
        old = pd.read_pickle(p)
        df = pd.concat([old, df]).drop_duplicates(subset=["date"]).sort_values("date")
    df.to_pickle(p)
    print("KP 商品情绪 最新 %s: 商品情绪 %.1f / CTA %.1f / 宏观 %.1f / 南华 %.1f  (共 %d 行)" % (
          day, last[1], last[2], last[3], last[4], len(df)))
    return df


if __name__ == "__main__":
    main()