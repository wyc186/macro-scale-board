import sys
try: sys.stdout.reconfigure(encoding="utf-8")
except: pass
import pandas as pd, akshare as ak
from config import RAW
w = ak.stock_a_high_low_statistics(symbol="all")
w["date"] = pd.to_datetime(w["date"])
w = w.set_index("date").sort_index()
w.to_pickle(RAW / "width.pkl")
print("width cached:", w.index[0].date(), "->", w.index[-1].date(), "rows", len(w))