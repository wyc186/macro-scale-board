import sys
try: sys.stdout.reconfigure(encoding="utf-8")
except: pass
import pandas as pd, akshare as ak
for fn in ["macro_china_shibor_all", "repo_rate_hist"]:
    try:
        d = getattr(ak, fn)()
        print(fn, d.shape, list(d.columns)[:8])
        print(d.tail(2).to_string()[:300])
    except Exception as e:
        print(fn, "FAIL", str(e)[:100])
