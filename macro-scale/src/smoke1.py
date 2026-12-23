import json, pandas as pd, akshare as ak
from util import read_cache, with_retry
import balances as B
bonds=read_cache("bonds"); dxy=read_cache("dxy")["dxy"]; margin=read_cache("margin")
fut=read_cache("futures"); idx=read_cache("index"); pe=read_cache("pe300"); pb=read_cache("all_pb")
w=with_retry(lambda: ak.stock_a_high_low_statistics(symbol="all")); w["date"]=pd.to_datetime(w["date"]); w=w.set_index("date").sort_index()
for f in [B.t1(bonds,dxy), B.t3(margin), B.t5(fut), B.t4(idx,w), B.t2(pe,pb,bonds["cn10"])]:
    print("="*10, f["id"], f["name"], "T=",f["score"], "dir=",f["direction"], "conf=",f["confidence"])
    for s in f["subs"]:
        print(f"   {s['name']:<28} v={s['value']} pct={s['pct']} n={s['n']} s={s['score']} note={s.get('note')}")
