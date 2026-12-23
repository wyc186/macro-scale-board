import sys
try: sys.stdout.reconfigure(encoding="utf-8")
except: pass
import numpy as np, pandas as pd, akshare as ak
from config import CACHE
m = pd.read_pickle(CACHE / "margin.pkl")
b = m["margin_bal"].dropna()
IDX = [("上证综指", "sh000001"), ("深证成指", "sz399001"), ("沪深300", "sh000300"),
       ("创业板指", "sz399006"), ("科创50", "sh000688")]
def monthly(code):
    h = ak.stock_zh_index_daily(symbol=code); h["date"] = pd.to_datetime(h["date"])
    s = h.set_index("date")["close"].astype(float).sort_index().resample("ME").last()
    s.index = s.index.to_period("M").to_timestamp("M")
    return s
dy = b.resample("ME").last()
df = pd.DataFrame({"bal": dy})
# 候选水平定义（全部走前，只用 t 及以前）
df["pct20"] = [ (dy.iloc[max(0,i-59):i+1] < dy.iloc[i]).mean()*100 if i >= 23 else np.nan for i in range(len(dy)) ]
logb = np.log(dy)
df["z60"] = [ (logb.iloc[max(0,i-59):i+1].iloc[-1] - logb.iloc[max(0,i-59):i+1].mean()) / (logb.iloc[max(0,i-59):i+1].std() + 1e-9) if i >= 23 else np.nan for i in range(len(dy)) ]
df["dd3y"] = [ (1 - dy.iloc[i] / dy.iloc[max(0,i-35):i+1].max())*100 if i >= 35 else np.nan for i in range(len(dy)) ]
df["chg20"] = dy.pct_change(20) * 100
df = df.dropna()
print("样本 %d 月 %s ~ %s" % (len(df), df.index[0].date(), df.index[-1].date()))
print("候选水平相关性 (彼此):")
print(df[["pct20","z60","dd3y","chg20"]].corr().round(2).to_string())
print()
for name, code in IDX:
    s = monthly(code)
    d = df.join(pd.DataFrame({("f%d"%h): (s.shift(-h)/s-1)*100 for h in [1,3,6,12]}))
    d = d.dropna(subset=["f12"])
    print("== %s (n=%d) ==" % (name, len(d)))
    print("   因子       未来1M   未来6M   未来12M")
    for f in ["pct20", "z60", "dd3y", "chg20"]:
        r = [d[[f, "f%d"%h]].dropna().corr().iloc[0,1] for h in [1,6,12]]
        print("   %-6s   %+6.2f   %+6.2f   %+6.2f" % (f, r[0], r[1], r[2]))
    print()