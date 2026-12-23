import sys
try: sys.stdout.reconfigure(encoding="utf-8")
except: pass
import akshare as ak, pandas as pd
def t(n, f):
    try:
        d = f()
        print("OK %s: %s cols=%s" % (n, d.shape, list(d.columns)[:8]))
        print("   head:", str(d.head(2).values)[:300])
    except Exception as e:
        print("FAIL %s: %s" % (n, str(e)[:100]))
t("sse_20220104", lambda: ak.stock_margin_detail_sse(date="20220104"))
t("szse_20220104", lambda: ak.stock_margin_detail_szse(date="20220104"))
t("sse_20180102", lambda: ak.stock_margin_detail_sse(date="20180102"))