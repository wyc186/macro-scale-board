import sys
try: sys.stdout.reconfigure(encoding="utf-8")
except: pass
import akshare as ak
for sym in ["000300", "000905"]:
    try:
        d = ak.stock_zh_index_value_csindex(symbol=sym)
        print(sym, d.shape, list(d.columns)[:10])
        print(d.tail(2).to_string()[:400])
    except Exception as e:
        print(sym, "FAIL", str(e)[:100])