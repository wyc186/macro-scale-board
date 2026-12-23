import sys
try: sys.stdout.reconfigure(encoding="utf-8")
except: pass
import pandas as pd
from config import CACHE
for n in ["bonds", "dxy"]:
    try:
        d = pd.read_pickle(CACHE / (n + ".pkl"))
        print(n, type(d).__name__, getattr(d, "shape", ""))
        if hasattr(d, "columns"):
            print("  cols", list(d.columns))
            print("  last", d.index[-1])
        else:
            print("  index", getattr(d, "index", "")[-1:])
    except Exception as e:
        print(n, "ERR", str(e)[:80])