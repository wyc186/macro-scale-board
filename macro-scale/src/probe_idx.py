import sys
try: sys.stdout.reconfigure(encoding="utf-8")
except: pass
import akshare as ak
names = [n for n in dir(ak) if any(k in n.lower() for k in ["csindex", "index_value", "valuation", "gu_zhi", "pe_"])]
print("候选:", names[:40])
for n in names[:20]:
    print(" -", n)