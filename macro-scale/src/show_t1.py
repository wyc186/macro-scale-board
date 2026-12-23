import json, glob, sys
try: sys.stdout.reconfigure(encoding="utf-8")
except: pass
f = sorted(glob.glob("../outputs/snapshot_*.json"))[-1]
s = json.load(open(f, encoding="utf-8"))
for b in s["balances"]:
    if b["id"] != "T1":
        continue
    print("T1 得分", b["score"], "方向", b["direction"], "置信度", b["confidence"])
    for k, v in b.items():
        if k in ("id", "name", "score", "direction", "confidence"):
            continue
        print("--", k, ":", json.dumps(v, ensure_ascii=False)[:400])