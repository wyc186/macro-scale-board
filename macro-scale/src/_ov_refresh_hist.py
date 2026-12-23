# -*- coding: utf-8 -*-
import sys, json
sys.stdout.reconfigure(encoding='utf-8')
from pathlib import Path
import pandas as pd
OUT = Path('../outputs').resolve(); KP = OUT/'kp'; ROOT = OUT.parent
i1 = pd.read_pickle(ROOT/"data"/"raw"/"index"/"sh000001.pkl")["close"]
i2 = pd.read_pickle(ROOT/"data"/"raw"/"index"/"US_INX.pkl")["close"]
i1.index = pd.to_datetime(i1.index); i2.index = pd.to_datetime(i2.index)
df = pd.DataFrame({"sh": i1, "spx": i2}).dropna()
hist = {"d": [x.strftime("%Y-%m-%d") for x in df.index],
        "sh": [round(float(v), 2) for v in df["sh"]],
        "spx": [round(float(v), 2) for v in df["spx"]]}
hb = json.loads((KP/"hist_balances.json").read_text(encoding="utf-8"))
pos = {x: i for i, x in enumerate(hb["d"])}
for k in ["T1","T2","T3","T4","T5","T6","R","D","scen","w"]:
    if k in hb:
        hist[k] = hb[k] if k == "w" else [hb[k][pos[x]] if x in pos else None for x in hist["d"]]
h = (OUT/'kb.html').read_text(encoding='utf-8')
s0 = h.index('<script>') + len('<script>'); s1 = h.index('</script>', s0)
S = h[s0:s1]
iC = S.index('window.__CARDS__ = ') + len('window.__CARDS__ = ')
dec = json.JSONDecoder(); _, idx = dec.raw_decode(S[iC:])
S2 = S[:iC+idx] + ';\nwindow.__OVHIST__ = ' + json.dumps(hist, ensure_ascii=False) + ';\n' + Path('_interactive.js').read_text(encoding='utf-8')
h = h[:s0] + S2 + h[s1:]
(OUT/'kb.html').write_text(h, encoding='utf-8')
print('hist+js refreshed')
