import sys
try: sys.stdout.reconfigure(encoding="utf-8")
except: pass
import pandas as pd, pricing
from util import read_cache
import balances as B
pol=pricing.next_fomc()
b=read_cache("bonds"); d=read_cache("dxy")["dxy"]
r=B.t1(b,d,pol)
print("T1 score",r["score"],"dir",r["direction"])
for e in r["base"]["evidence"]:
    print("  ", e["name"], "->", e["hold"], e["value"])
print("n_hold", r["base"]["n_hold"], "rebuild", r["base"]["rebuild"])
print("policy expected_bp", pol.get("expected_bp"))
