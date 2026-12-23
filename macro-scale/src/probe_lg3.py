import sys, time
try: sys.stdout.reconfigure(encoding="utf-8")
except: pass
import akshare as ak
for name, fn in [("all_pb", lambda: ak.stock_a_all_pb()), ("pe_lg", lambda: ak.stock_index_pe_lg(symbol="沪深300")),
                 ("gxl_retry", lambda: ak.stock_a_gxl_lg())]:
    for i in range(2):
        try:
            d = fn()
            print("%-10s OK %s  last=%s" % (name, d.shape, str(d.iloc[-1].values)[:120]))
            break
        except Exception as e:
            print("%-10sFAIL %s" % (name, str(e)[:90])); time.sleep(3)