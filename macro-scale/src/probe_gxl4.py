import sys, time
try: sys.stdout.reconfigure(encoding="utf-8")
except: pass
import pandas as pd, akshare as ak
for sym in ["上证A股", "深证A股", "创业板", "科创板"]:
    try:
        d = ak.stock_a_gxl_lg(symbol=sym)
        d["日期"] = pd.to_datetime(d["日期"])
        s = d.set_index("日期")["股息率"].astype(float).sort_index()
        print("%-6s n=%4d  %s -> %s  现在 %.2f" % (sym, len(s), s.index[0].date(), s.index[-1].date(), s.iloc[-1]))
    except Exception as e:
        print("%-6s FAIL %s" % (sym, str(e)[:80]))
    time.sleep(1)