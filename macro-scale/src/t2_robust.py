import sys
try: sys.stdout.reconfigure(encoding="utf-8")
except: pass
import numpy as np, pandas as pd, akshare as ak
from config import CACHE
m = pd.read_pickle(CACHE / "margin.pkl")
b = m["margin_bal"].dropna()
h = ak.stock_zh_index_daily(symbol="sh000300"); h["date"] = pd.to_datetime(h["date"])
px = h.set_index("date")["close"].astype(float).sort_index().resample("ME").last()
px.index = px.index.to_period("M").to_timestamp("M")
dy = b.resample("ME").last()
df = pd.DataFrame({"bal": dy})
df["pct20"] = [ (dy.iloc[max(0,i-59):i+1] < dy.iloc[i]).mean()*100 if i >= 23 else np.nan for i in range(len(dy)) ]
logb = np.log(dy)
df["z60"] = [ (logb.iloc[max(0,i-59):i+1].iloc[-1] - logb.iloc[max(0,i-59):i+1].mean()) / (logb.iloc[max(0,i-59):i+1].std()+1e-9) if i >= 23 else np.nan for i in range(len(dy)) ]
df["chg"] = dy.pct_change(20) * 100
df["z_chg_full"] = (df.chg - df.chg.mean()) / df.chg.std()
ch = df.chg
df["z_chg_roll"] = [ (ch.iloc[max(0,i-59):i+1].iloc[-1] - ch.iloc[max(0,i-59):i+1].mean()) / (ch.iloc[max(0,i-59):i+1].std()+1e-9) if i >= 23 else np.nan for i in range(len(dy)) ]
df = df.dropna()
# 统一样本：从有 z_chg_roll 的时点起
df = df.loc["2016-04-30":]
print("统一后样本 %d 月  %s ~ %s" % (len(df), df.index[0].date(), df.index[-1].date()))

def reg(cols, y, label):
    d = df.assign(y=y).dropna()
    X = np.column_stack([np.ones(len(d))] + [d[c].values for c in cols])
    beta, *_ = np.linalg.lstsq(X, d.y.values, rcond=None)
    resid = d.y.values - X @ beta; n, k = X.shape
    se = np.sqrt(np.diag(resid @ resid / (n-k) * np.linalg.inv(X.T @ X)))
    print("  %-46s n=%3d " % (label, n) + "  ".join("%s %+6.2f(t%+5.2f)" % (c, beta[i+1], beta[i+1]/se[i+1]) for i, c in enumerate(cols)))

for hh in [1, 12]:
    ret = (px.shift(-hh)/px - 1) * 100
    print()
    print("未来 %d 个月收益  ~ 水平 + 变化" % hh)
    for lv in ["pct20", "z60"]:
        for cv in ["z_chg_full", "z_chg_roll"]:
            reg([lv, cv], ret, "%s + %s" % (lv, cv))