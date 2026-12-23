# -*- coding: utf-8 -*-
"""T1 分档 x 标普500 前向收益（含相对基准的超额）。"""
import sys, json, time, requests
try: sys.stdout.reconfigure(encoding="utf-8")
except: pass
import numpy as np, pandas as pd
from pathlib import Path
OUT = Path(__file__).resolve().parents[1] / "outputs"
H = {"User-Agent": "Mozilla/5.0"}


def y(sym):
    for _ in range(3):
        try:
            j = requests.get("https://query1.finance.yahoo.com/v8/finance/chart/" + sym +
                             "?range=20y&interval=1d", headers=H, timeout=30).json()
            r = j["chart"]["result"][0]
            ts = pd.to_datetime(r["timestamp"], unit="s", utc=True).tz_convert("UTC").tz_localize(None)
            s = pd.Series(r["indicators"]["quote"][0]["close"], index=ts).dropna()
            return s[~s.index.duplicated(keep="last")].sort_index()
        except Exception as e:
            print("[WARN] yahoo %s 失败: %s" % (sym, str(e)[:60]))
            time.sleep(2)
    # 回退：本地缓存的标普（US_INX.pkl）
    p = OUT.parent / "data" / "raw" / "index" / "US_INX.pkl"
    s = pd.read_pickle(p)["close"]
    s.index = pd.to_datetime(s.index)
    print("[WARN] 用本地缓存标普替代 yahoo")
    return s


sc = json.loads((OUT / "kp" / "t1_score.json").read_text(encoding="utf-8"))
m = pd.Series({pd.Timestamp(a): v for a, v in sc["series"][0]["data"]}).sort_index()
sp = y("%5EGSPC").resample("ME").last()
sp.index = sp.index.to_period("M").to_timestamp("M")
d = pd.DataFrame({"T": m, "r6": (sp.shift(-6)/sp - 1)*100, "r12": (sp.shift(-12)/sp - 1)*100}).dropna()
d["bin"] = pd.cut(d["T"], [-1, -0.26, 0.0, 0.33, 1],
                   labels=["≤ −0.26 紧缩", "−0.26 ~ 0", "0 ~ +0.33", "≥ +0.33 宽松"])
base6 = float(d.r6.mean()); base12 = float(d.r12.mean())
rows = []
for k, x in d.groupby("bin", observed=True):
    rows.append({"label": str(k), "n": int(len(x)),
                 "r6": round(float(x.r6.mean()), 2),
                 "r12": round(float(x.r12.mean()), 2),
                 "win": int(round((x.r6 > 0).mean() * 100)),
                 "ex6": round(float(x.r6.mean()) - base6, 1)})
out = {"rows": rows, "base6": round(base6, 2), "n_total": int(len(d)),
       "period": "%s ~ %s" % (d.index[0].strftime("%Y-%m"), d.index[-1].strftime("%Y-%m")),
       "spearman": round(float(d["T"].corr(d.r6, method="spearman")), 3)}
(OUT / "kp" / "t1_spx.json").write_text(json.dumps(out, ensure_ascii=False), encoding="utf-8")
print("base6 %.2f  spearman %.3f  n=%d" % (base6, out["spearman"], len(d)))
for r in rows:
    print(r)