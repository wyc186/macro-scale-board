import sys, json, requests
try: sys.stdout.reconfigure(encoding="utf-8")
except: pass
import numpy as np, pandas as pd, akshare as ak
from pathlib import Path
from config import RAW
OUT = Path(__file__).resolve().parents[1] / "outputs"
H = {"User-Agent": "Mozilla/5.0"}
def y(sym):
    j = requests.get("https://query1.finance.yahoo.com/v8/finance/chart/" + sym +
                     "?range=20y&interval=1d", headers=H, timeout=30).json()
    r = j["chart"]["result"][0]
    ts = pd.to_datetime(r["timestamp"], unit="s", utc=True).tz_convert("UTC").tz_localize(None)
    s = pd.Series(r["indicators"]["quote"][0]["close"], index=ts).dropna()
    return s[~s.index.duplicated(keep="last")].sort_index()

dy = ak.stock_a_gxl_lg(); dy["日期"] = pd.to_datetime(dy["日期"])
dy = dy.set_index("日期")["股息率"].astype(float).sort_index()
cn10 = pd.read_pickle(RAW / "bonds_long.pkl")["cn10"]
sp = (dy.resample("ME").last() - cn10.resample("ME").last()).dropna()
dev = (sp - sp.rolling(60, min_periods=36).median()).dropna()

h = ak.stock_zh_index_daily(symbol="sh000300"); h["date"] = pd.to_datetime(h["date"])
hs = h.set_index("date")["close"].astype(float).sort_index().resample("ME").last()
hs.index = hs.index.to_period("M").to_timestamp("M")
ndx = y("%5ENDX").resample("ME").last(); ndx.index = ndx.index.to_period("M").to_timestamp("M")
spx = y("%5EGSPC").resample("ME").last(); spx.index = spx.index.to_period("M").to_timestamp("M")

d = pd.DataFrame({"dev": dev, "hs": hs, "ndx": ndx, "spx": spx}).dropna()
d["hs_r12"] = d.hs.pct_change(12) * 100
d["ndx_r12"] = d.ndx.pct_change(12) * 100
d = d.dropna()
print("样本 %d 月：%s -> %s" % (len(d), d.index[0].date(), d.index[-1].date()))
print()
print("偏离 vs 同期：")
print("  沪深300 水平      %+.3f" % d.dev.corr(d.hs, method="spearman"))
print("  沪深300 过去12月   %+.3f" % d.dev.corr(d.hs_r12, method="spearman"))
print("  纳指 水平         %+.3f" % d.dev.corr(d.ndx, method="spearman"))
print("  纳指 过去12月      %+.3f" % d.dev.corr(d.ndx_r12, method="spearman"))
print("  标普 水平         %+.3f" % d.dev.corr(d.spx, method="spearman"))
print()
print("纳指与沪深300 水平：%+.3f" % d.ndx.corr(d.hs, method="spearman"))