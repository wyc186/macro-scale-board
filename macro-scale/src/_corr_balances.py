import sys, json
try: sys.stdout.reconfigure(encoding="utf-8")
except: pass
import numpy as np, pandas as pd
from config import CACHE, RAW
KP = "../outputs/kp/"
ser = json.load(open(KP + "series.json", encoding="utf-8"))
# T1（日度原始）
t1 = pd.Series({pd.Timestamp(d): v for d, v in ser["T1S"]["series"][2]["data"]})
# T2（日度）
t2j = json.load(open(KP + "t2.json", encoding="utf-8"))
t2 = pd.Series({pd.Timestamp(d): v for d, v in t2j["series"][1]["data"]})
# T6（偏离：三档点合并）
t6j = json.load(open(KP + "t6.json", encoding="utf-8"))
pts = {}
for s in t6j["series"][:3]:
    for d, v in s["data"]:
        pts[pd.Timestamp(d)] = v
t6 = pd.Series(pts).sort_index()
# T5（ETF 5日净流入/市值）
fl = pd.read_pickle(CACHE / "etf_flow.pkl")["flow_norm"].dropna()
df = pd.DataFrame({"T1": t1.resample("ME").last(), "T2": t2.resample("ME").last(),
                   "T6": t6.resample("ME").last(), "T5": fl.resample("ME").last()}).dropna()
print("共同样本 %d 月  %s ~ %s" % (len(df), df.index[0].date(), df.index[-1].date()))
print()
print("Spearman 相关矩阵：")
print(df.corr(method="spearman").round(2).to_string())
print()
print("Pearson：")
print(df.corr().round(2).to_string())