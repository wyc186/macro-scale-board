import sys
try: sys.stdout.reconfigure(encoding="utf-8")
except: pass
import akshare as ak
cands = [n for n in dir(ak) if any(k in n.lower() for k in ["shibor","repo","dr007","m1","m2","social","lhb","money_supply"])]
print("候选:", cands[:40])
