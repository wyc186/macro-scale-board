import sys
try: sys.stdout.reconfigure(encoding="utf-8")
except: pass
import akshare as ak, pandas as pd
names = dir(ak)
print("trade:", [n for n in names if "trade" in n.lower() and "china" in n.lower()])
print("usa:", [n for n in names if n.startswith("macro_usa")][:20])
def t(n, f):
    try:
        d = f()
        print("OK %s: %s cols=%s" % (n, d.shape, list(d.columns)[:6]))
        print("   tail:", str(d.tail(1).values)[:180])
    except Exception as e:
        print("FAIL %s: %s" % (n, str(e)[:80]))
t("trade_balance", lambda: ak.macro_china_trade_balance())
t("hgjck", lambda: ak.macro_china_hgjck())