import sys, traceback
try: sys.stdout.reconfigure(encoding="utf-8")
except: pass
import akshare as ak
ns = [n for n in dir(ak) if "gxl" in n.lower() or "dividend" in n.lower()]
print("候选函数:", ns)
for n in ns:
    print()
    print("尝试", n)
    try:
        d = getattr(ak, n)()
        print("  OK", d.shape, list(d.columns)[:6])
        print("  tail", str(d.tail(1).values)[:160])
    except Exception as e:
        print("  FAIL", str(e)[:100])