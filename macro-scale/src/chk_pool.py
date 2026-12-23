import json, pandas as pd
from pathlib import Path
from config import RAW
meta=json.loads((RAW/"etf_pool.json").read_text(encoding="utf-8"))
codes=meta["codes"]
have=[c for c in codes if (RAW/"etf_px"/f"{c}.pkl").exists()]
print("pool",len(codes),"prices",len(have),"coverage",meta["coverage"])
missing=[c for c in codes if c not in have]
print("missing",missing)
for c in have[:3]:
    d=pd.read_pickle(RAW/"etf_px"/f"{c}.pkl"); print(c,len(d),d.index.min().date(),d.index.max().date())
