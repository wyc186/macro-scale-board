import sys, time
try: sys.stdout.reconfigure(encoding="utf-8")
except: pass
import akshare as ak
for i in range(3):
    try:
        d = ak.stock_a_gxl_lg()
        print("OK stock_a_gxl_lg", d.shape, d.tail(1).values)
        break
    except Exception as e:
        print("fail", i, str(e)[:80]); time.sleep(3)
else:
    print("all retries failed")
print()
try:
    d = ak.stock_a_indicator_lg(symbol="all")
    print("stock_a_indicator_lg shape", d.shape)
    print("cols", [c for c in d.columns][:12])
    print(d.tail(1).to_string()[:300])
except Exception as e:
    print("indicator fail", str(e)[:100])