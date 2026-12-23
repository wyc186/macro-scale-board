import sys
try: sys.stdout.reconfigure(encoding="utf-8")
except: pass
import numpy as np, pandas as pd, akshare as ak
sh = ak.macro_china_shibor_all()
sh["日期"] = pd.to_datetime(sh["日期"])
sh = sh.set_index("日期").sort_index()
s3 = sh["3M-定价"].astype(float)
def px(code):
    h = ak.stock_zh_index_daily(symbol=code); h["date"] = pd.to_datetime(h["date"])
    s = h.set_index("date")["close"].astype(float).sort_index().resample("ME").last()
    s.index = s.index.to_period("M").to_timestamp("M"); return s
IDX = [("上证","sh000001"),("深证","sz399001"),("沪深300","sh000300"),("创业板","sz399006"),("科创50","sh000688")]
sm = s3.resample("ME").last().dropna()
print("shibor 3M 样本", sm.index[0].date(), sm.index[-1].date(), len(sm))
for h in [1, 6, 12, 24]:
    row = []
    for name, code in IDX:
        s = px(code)
        d = pd.DataFrame({"r": sm, "f": (s.shift(-h)/s-1)*100}).dropna()
        row.append(d.r.corr(d.f, method="spearman") if len(d) > 20 else np.nan)
    print("%2dM IC: " % h + "  ".join("%s %+.2f" % (IDX[i][0], row[i]) for i in range(len(row))))
