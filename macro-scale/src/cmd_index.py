import sys
try: sys.stdout.reconfigure(encoding="utf-8")
except: pass
import akshare as ak, pandas as pd
def t(n, f):
    try:
        d = f()
        print("OK %s: %s cols=%s" % (n, d.shape, list(d.columns)[:6]))
        print("   head:", str(d.head(1).values)[:160])
        print("   tail:", str(d.tail(1).values)[:160])
    except Exception as e:
        print("FAIL %s: %s" % (n, str(e)[:90]))
t("commodity_price_index", lambda: ak.macro_china_commodity_price_index())
t("ccidx", lambda: ak.futures_index_ccidx(symbol="中证商品期货指数"))