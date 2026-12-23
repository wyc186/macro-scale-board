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
    h = ak.stock_zh_index_daily(symbol=code)
    h["date"] = pd.to_datetime(h["date"])
    s = h.set_index("date")["close"].astype(float).sort_index().resample("ME").last()
    s.index = s.index.to_period("M").to_timestamp("M")
    return s

# 水平分位：走前（用过去 60 个月，含当月之前的全部历史）
dy = b.resample("ME").last()
df = pd.DataFrame({"bal": dy})
df["lvl"] = [ (dy.iloc[max(0,i-59):i+1] < dy.iloc[i]).mean()*100 if i >= 23 else np.nan for i in range(len(dy)) ]
df = df.dropna()
df["bucket"] = pd.cut(df.lvl, [-1, 20, 50, 80, 101], labels=["<20 低", "20-50", "50-80", ">80 高"])
print("样本 %d 个月  %s ~ %s" % (len(df), df.index[0].date(), df.index[-1].date()))
print("各档月份数:", df.bucket.value_counts().sort_index().to_dict())
print()
for name, code in IDX:
    s = monthly(code)
    out = {}
    for h in [1, 3, 6, 12]:
        out["f%d" % h] = (s.shift(-h) / s - 1) * 100
    d = df.join(pd.DataFrame(out))
    d = d.dropna(subset=["f1"])
    # 用当前时间之后的指数收益（需要历史都在）
    print("== %s ==" % name)
    print("  水平分位        n    未来1M   未来6M   未来12M  12M胜率")
    for bt in ["<20 低", "20-50", "50-80", ">80 高"]:
        g = d[d.bucket == bt]
        if len(g) < 5:
            print("  %-10s %4d   样本不足" % (bt, len(g))); continue
        print("  %-10s %4d   %+6.1f%%  %+7.1f%%  %+7.1f%%   %3d%%" % (
              bt, len(g), g.f1.mean(), g.f6.mean(), g.f12.mean(), (g.f12 > 0).mean()*100 if g.f12.notna().any() else 0))
    # 相关系数：水平分位 vs 未来收益
    r1 = d[["lvl","f1"]].dropna().corr().iloc[0,1]
    r6 = d[["lvl","f6"]].dropna().corr().iloc[0,1]
    r12 = d[["lvl","f12"]].dropna().corr().iloc[0,1]
    print("  corr(lvl, 未来1M/6M/12M) = %+.2f / %+.2f / %+.2f" % (r1, r6, r12))
    print()