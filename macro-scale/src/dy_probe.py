import sys
try: sys.stdout.reconfigure(encoding="utf-8")
except: pass
import akshare as ak, pandas as pd
for nm, fn in [("gxl_lg", lambda: ak.stock_a_gxl_lg()),
               ("index_pe_lg", lambda: ak.stock_index_pe_lg(symbol="沪深300"))]:
    try:
        d = fn()
        print("OK %s: %s cols=%s" % (nm, d.shape, list(d.columns)[:10]))
        print("   head:", str(d.head(1).values)[:200])
        print("   tail:", str(d.tail(1).values)[:200])
    except Exception as e:
        print("FAIL %s: %s" % (nm, str(e)[:90]))