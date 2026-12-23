import pandas as pd, json
from config import RAW
from util import read_cache
def show(name, s):
    s=s.dropna()
    print(f"{name:16s} n={len(s):6d}  {s.index[0].date()} -> {s.index[-1].date()}")
show("bonds", read_cache("bonds")["cn10"])
show("dxy", read_cache("dxy")["dxy"])
show("margin_bal", read_cache("margin")["margin_bal"])
f=read_cache("futures"); print(f"futures          n={len(f):6d}  {f.index[0].date()} -> {f.index[-1].date()}  cols={f.shape[1]}")
i=read_cache("index"); print(f"index            n={len(i):6d}  {i.index[0].date()} -> {i.index[-1].date()}  cols={i.shape[1]}")
flow=read_cache("etf_flow"); show("etf_flow", flow["flow_norm"])
meta=json.loads((RAW/"etf_pool.json").read_text(encoding="utf-8")); print("pool", len(meta["codes"]), "coverage", round(meta["coverage"]*100,1),"%")
nf=read_cache("newfund"); print(f"newfund months   n={len(nf)}  {nf.index[0].date()} -> {nf.index[-1].date()}")
pe=read_cache("pe300"); print(f"pe300            n={len(pe)}  {pe.index[0].date()} -> {pe.index[-1].date()}")
