import sys
try: sys.stdout.reconfigure(encoding="utf-8")
except: pass
import numpy as np, pandas as pd, akshare as ak
from pathlib import Path
from config import RAW

dy = ak.stock_a_gxl_lg(); dy["日期"] = pd.to_datetime(dy["日期"])
dy = dy.set_index("日期")["股息率"].astype(float).sort_index()
cn10 = pd.read_pickle(RAW / "bonds_long.pkl")["cn10"]
sp = (dy.resample("ME").last() - cn10.resample("ME").last()).dropna()
med = sp.rolling(60, min_periods=36).median()
dev = (sp - med).dropna()
h = ak.stock_zh_index_daily(symbol="sh000300"); h["date"] = pd.to_datetime(h["date"])
hs = h.set_index("date")["close"].astype(float).sort_index().resample("ME").last()
hs.index = hs.index.to_period("M").to_timestamp("M")
d = pd.DataFrame({"sp": sp, "dev": dev,
                  "past6": (hs/hs.shift(6)-1)*100,
                  "past12": (hs/hs.shift(12)-1)*100,
                  "f6": (hs.shift(-6)/hs-1)*100,
                  "f12": (hs.shift(-12)/hs-1)*100}).dropna()

cur = {"dev": float(dev.iloc[-1]), "past6": -18.9}
print("当前：dev %+.2f  past6 %+.1f%%" % (cur["dev"], cur["past6"]))

# 标准化（用全样本的稳健尺度）
dv_sd = d.dev.std(); p6_sd = d.past6.std()
d["dist"] = np.sqrt(((d.dev - cur["dev"]) / dv_sd) ** 2 + ((d.past6 - cur["past6"]) / p6_sd) ** 2)
near = d.sort_values("dist").head(12)
print()
print("最相近的 12 个月（按 dev + past6 的标准化距离）：")
print("%-10s %7s %8s %8s %8s" % ("月份", "dev", "past6", "未来6M", "未来12M"))
for t, r in near.iterrows():
    print("%-10s %+7.2f %+7.1f%% %+7.1f%% %+7.1f%%" % (t.strftime("%Y-%m"), r.dev, r.past6, r.f6, r.f12))
print()
print("这 12 个的平均：未来6M %+.1f%%  未来12M %+.1f%%" % (near.f6.mean(), near.f12.mean()))
print("全样本平均：    未来6M %+.1f%%  未来12M %+.1f%%" % (d.f6.mean(), d.f12.mean()))