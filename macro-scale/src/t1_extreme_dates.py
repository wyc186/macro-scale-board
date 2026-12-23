import sys, json
try: sys.stdout.reconfigure(encoding="utf-8")
except: pass
import pandas as pd, numpy as np
from pathlib import Path
OUT = Path(__file__).resolve().parents[1] / "outputs"
sc = json.loads((OUT / "kp" / "t1_score.json").read_text(encoding="utf-8"))
d = pd.Series({pd.Timestamp(a): v for a, v in sc["series"][2]["data"]}).sort_index()
m = d.resample("ME").mean()
hi = m[m >= 0.30]
lo = m[m <= -0.30]
print("T1>=0.30 的月份：")
for t, v in hi.items():
    print("  %s  %+.2f" % (t.date(), v))
print()
print("T1<=-0.30 的月份：")
for t, v in lo.items():
    print("  %s  %+.2f" % (t.date(), v))