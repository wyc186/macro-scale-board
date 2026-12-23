import json, glob, pandas as pd
f=sorted(glob.glob("outputs/snapshot_*.json"))[-1]
s=json.load(open(f,encoding="utf-8"))
c=s["composite"]; g=s["global_pricing"]
print("snapshot", f)
print("R",c["R"],"D",c["D"],"N",c["N"],"scenario",c["scenario"])
print("T6", g.get("score"), g.get("direction"))
for b in s["balances"]:
    print(f'  {b["id"]} T={b["score"]:+.2f} dir={b["direction"]} conf={b["confidence"]}')
d=pd.read_csv("outputs/drill_forecasts.csv")
r=d[(d.run_date=="2026-12-10")&(d.target=="S&P500")].iloc[-1]
print("SPX 20:00: f3=%.2f f4=%.2f p_pm=%s t6=%s"%(r.f3,r.f4,r.p_pm,r.t6_score))
