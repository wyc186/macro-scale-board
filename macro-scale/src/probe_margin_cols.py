import sys
try: sys.stdout.reconfigure(encoding="utf-8")
except: pass
import akshare as ak
d = ak.stock_margin_account_info()
print("columns:", list(d.columns))
print(d.tail(1).to_string()[:800])
ns = [n for n in dir(ak) if "margin" in n.lower()]
print("margin funcs:", ns)