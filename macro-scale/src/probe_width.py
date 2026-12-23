import sys
try: sys.stdout.reconfigure(encoding="utf-8")
except: pass
import akshare as ak
names = [n for n in dir(ak) if any(k in n.lower() for k in ["high_low", "new_high", "activity", "breadth", "up_down"])]
print("候选:", names)
for fn in ["stock_a_high_low_statistics", "stock_market_activity_legu"]:
    try:
        d = getattr(ak, fn)()
        print(fn, "OK", d.shape, list(d.columns)[:8])
        print(d.tail(2).to_string()[:300])
    except Exception as e:
        print(fn, "FAIL", str(e)[:120])