import sys
try: sys.stdout.reconfigure(encoding="utf-8")
except: pass
import pandas as pd, akshare as ak
from config import RAW
df = ak.bond_zh_us_rate(start_date="20050101")
df["日期"] = pd.to_datetime(df["日期"])
df = df.set_index("日期").sort_index()
out = pd.DataFrame({"cn2": df["中国国债收益率2年"], "cn10": df["中国国债收益率10年"],
                    "us2": df["美国国债收益率2年"], "us10": df["美国国债收益率10年"]})
out.to_pickle(RAW / "bonds_long.pkl")
print("bonds_long restored:", out.index[0].date(), "->", out.index[-1].date(), "rows", len(out))