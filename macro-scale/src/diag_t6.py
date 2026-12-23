import pandas as pd
from pathlib import Path
RAW = Path("../data/raw/polymarket")
print([p.name for p in RAW.iterdir()][:10])
h = pd.read_pickle(RAW / "SPX_history.pkl")
print(type(h))
if isinstance(h, dict):
    ks = list(h.keys())[:3]
    print("keys", ks)
    for k in ks:
        v = h[k]
        print(" type", type(v), "len", len(v) if hasattr(v, "__len__") else "-")
        print(" sample", str(v)[:200])
else:
    print(h.head())
    print(h.shape)