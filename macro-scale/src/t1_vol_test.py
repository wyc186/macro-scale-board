# -*- coding: utf-8 -*-
"""T1 极端 → 未来波动率更高？"""
import sys, json
try: sys.stdout.reconfigure(encoding="utf-8")
except: pass
import numpy as np, pandas as pd, akshare as ak, requests
from pathlib import Path
OUT = Path(__file__).resolve().parents[1] / "outputs"
H = {"User-Agent": "Mozilla/5.0"}


def spx():
    j = requests.get("https://query1.finance.yahoo.com/v8/finance/chart/%5EGSPC?range=20y&interval=1d",
                     headers=H, timeout=30).json()
    r = j["chart"]["result"][0]
    ts = pd.to_datetime(r["timestamp"], unit="s", utc=True).tz_convert("UTC").tz_localize(None)
    s = pd.Series(r["indicators"]["quote"][0]["close"], index=ts).dropna()
    return s[~s.index.duplicated(keep="last")].sort_index()


def hs300():
    h = ak.stock_zh_index_daily(symbol="sh000300")
    h["date"] = pd.to_datetime(h["date"])
    return h.set_index("date")["close"].astype(float).sort_index()


def fwd_vol(px, k):
    ret = np.log(px).diff()
    rv = ret.rolling(k).std() * np.sqrt(252) * 100
    return rv.shift(-k)


def report(name, px, d):
    m = px.resample("ME").last()
    m.index = m.index.to_period("M").to_timestamp("M")
    # 月末对应的未来 21 日波动
    vol = fwd_vol(px, 21)
    vol_m = vol.resample("ME").last()
    vol_m.index = vol_m.index.to_period("M").to_timestamp("M")
    sc = d.resample("ME").mean()
    df = pd.DataFrame({"T1": sc, "absT1": sc.abs(), "vol": vol_m}).dropna()
    if len(df) < 50:
        print(name, "样本不足"); return
    print("== %s ===" % name)
    print("  样本 %d 月" % len(df))
    print("  corr(|T1|, 未来21日波动) = %+.3f (Pearson) / %+.3f (Spearman)" %
          (df.absT1.corr(df.vol), df.absT1.corr(df.vol, method="spearman")))
    df["q"] = pd.qcut(df.absT1, 5, labels=["最平静", "2", "3", "4", "最极端"])
    t = df.groupby("q", observed=True).agg(n=("vol", "size"),
        未来波动=("vol", lambda s: round(s.mean(), 1)),
        波动中位=("vol", lambda s: round(s.median(), 1)))
    print(t.to_string())
    base = df.vol.mean()
    print("  全样本平均波动 %.1f%%；极端组/平均 = %.2fx" % (base, t.loc["最极端", "未来波动"] / base))
    print()


def main():
    sc = json.loads((OUT / "kp" / "t1_score.json").read_text(encoding="utf-8"))
    d = pd.Series({pd.Timestamp(a): v for a, v in sc["series"][2]["data"]}).sort_index()
    report("标普500", spx(), d)
    report("沪深300", hs300(), d)


if __name__ == "__main__":
    main()