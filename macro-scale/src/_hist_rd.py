# -*- coding: utf-8 -*-
import sys
sys.stdout.reconfigure(encoding='utf-8')
from pathlib import Path
# 1) export_hist_balances: add R/D/scen/w arrays + override last with snapshot
p = Path('export_hist_balances.py'); s = p.read_text(encoding='utf-8')
anchor = "    data = {\"d\": [x.strftime(\"%Y-%m-%d\") for x in dates]}"
add = '''    # ---- 总天平（近似：用当前置信度权重回算；最后一点用快照真值覆盖）----
    try:
        sn = json.loads(sorted(OUT.glob("snapshot_*.json"))[-1].read_text(encoding="utf-8"))
        by = {b["id"]: b for b in sn.get("balances", [])}
        gp = sn.get("global_pricing") or {}
        cw = {"高": 1.0, "中": 0.75, "低": 0.5}
        keys = ["T1", "T2", "T3", "T4", "T5", "T6"]
        wts = []
        for k in keys:
            b = by.get(k) or (gp if k == "T6" else {})
            wts.append(cw.get(b.get("confidence", "低"), 0.5))
        for k in keys:
            b = by.get(k) or (gp if k == "T6" else {})
            if b.get("score") is not None:
                out[k][-1] = float(b["score"])
        R, D, SC = [], [], []
        for i in range(len(dates)):
            Wp = Wm = 0.0; nv = 0
            for j, k in enumerate(keys):
                v = out[k][i]
                if v is None: continue
                nv += 1; w = wts[j]
                if v > 0: Wp += w * v
                else: Wm += w * (-v)
            if Wp + Wm == 0:
                R.append(0.5); D.append(0); SC.append("NO_SIGNAL"); continue
            r = max(Wp, Wm) / (Wp + Wm); sv = Wp - Wm
            d = 1 if sv >= 0.10 else (-1 if sv <= -0.10 else 0)
            if nv < 3: scn = "LOW_COVERAGE"
            elif r >= 0.833: scn = "单边·风险端" if d == 1 else "单边·避险端"
            elif r >= 0.667: scn = "偏单边"
            else: scn = "高冲突"
            R.append(round(r, 3)); D.append(d); SC.append(scn)
        comp = sn.get("composite") or {}
        if comp.get("R") is not None:
            R[-1] = comp["R"]; D[-1] = comp["D"]; SC[-1] = comp["scenario"]
        globals()["_hist_extra"] = {"R": R, "D": D, "scen": SC, "w": wts}
    except Exception as e:
        print("hist R ERR", str(e)[:100]); _hist_extra = {}

    data = {"d": [x.strftime("%Y-%m-%d") for x in dates]}'''
if anchor not in s:
    print('hist anchor not found')
else:
    s = s.replace(anchor, add, 1)
    s = s.replace('''    for k in ["T1", "T2", "T3", "T4", "T5", "T6"]:
        data[k] = [None if (v is None or (isinstance(v, float) and v != v)) else round(float(v), 3)
                   for v in out[k]]
    (KP / "hist_balances.json").write_text''',
'''    for k in ["T1", "T2", "T3", "T4", "T5", "T6"]:
        data[k] = [None if (v is None or (isinstance(v, float) and v != v)) else round(float(v), 3)
                   for v in out[k]]
    for k, v in (_hist_extra or {}).items():
        data[k] = v
    (KP / "hist_balances.json").write_text''', 1)
p.write_text(s, encoding='utf-8')
print('export_hist patched')
