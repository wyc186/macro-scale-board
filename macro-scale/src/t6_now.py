import sys
try: sys.stdout.reconfigure(encoding="utf-8")
except: pass
import pandas as pd, akshare as ak
from pathlib import Path
from config import RAW
dy = ak.stock_a_gxl_lg(); dy["日期"] = pd.to_datetime(dy["日期"])
dy = dy.set_index("日期")["股息率"].astype(float).sort_index()
cn10 = pd.read_pickle(RAW / "bonds_long.pkl")["cn10"]
sp = (dy.resample("ME").last() - cn10.resample("ME").last()).dropna()
med = sp.rolling(60, min_periods=36).median()
dev = (sp - med).dropna()
cur = sp.iloc[-1]; dv = dev.iloc[-1]
thr = dev.quantile(0.2)
print("利差 %.2f%%  60月中位 %.2f%%  偏离 %+.2fpp" % (cur, med.iloc[-1], dv))
print("偏离的 20 分位 = %+.2fpp，当前%s" % (thr, "已跌破（警戒）" if dv <= thr else "未跌破"))
print("偏离历史区间 %+.2f ~ %+.2f" % (dev.min(), dev.max()))
print("当前偏离分位：%.0f%%" % ((dev < dv).mean() * 100))