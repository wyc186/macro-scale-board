import sys
sys.stdout.reconfigure(encoding='utf-8')
import pandas as pd
for f in ["sh000001","US_INX"]:
    d = pd.read_pickle("../data/raw/index/%s.pkl" % f)
    print(f, d.shape, str(d.index.min())[:10], str(d.index.max())[:10])
import json
h = json.load(open("../outputs/kp/hist_balances.json", encoding="utf-8"))
print("keys", [k for k in h], "len", len(h["d"]), "R" in h)
