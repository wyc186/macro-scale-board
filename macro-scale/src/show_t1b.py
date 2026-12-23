import json, glob, sys
try: sys.stdout.reconfigure(encoding="utf-8")
except: pass
f = sorted(glob.glob("../outputs/snapshot_*.json"))[-1]
s = json.load(open(f, encoding="utf-8"))
b = [x for x in s["balances"] if x["id"] == "T1"][0]
tot = 0
for sub in b["subs"]:
    w = sub["weight"]; sc = sub["score"]
    tot += w * sc
    print("%-22s 值=%-9s 分位=%-6s 打分=%+d 权重=%.2f  贡献=%+.3f" % (
        sub["name"], round(sub["value"], 3) if isinstance(sub["value"], (int, float)) else sub["value"],
        sub["pct"], sc, w, w * sc))
print("合计", round(tot, 3))