import sys, traceback
try: sys.stdout.reconfigure(encoding="utf-8")
except: pass
import pandas as pd
import fetch

for name, fn in [("futures", fetch.fetch_futures), ("margin", fetch.fetch_margin),
                 ("etf_shares", fetch.fetch_etf_shares)]:
    print("=== %s ===" % name)
    try:
        d = fn()
        if hasattr(d, "index"):
            print("  last index:", d.index[-1], "| rows", len(d))
        else:
            print("  result:", str(d)[:120])
    except Exception as e:
        print("  ERROR:", type(e).__name__, str(e)[:160])
    print()