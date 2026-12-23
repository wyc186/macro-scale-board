# -*- coding: utf-8 -*-
import sys, json, glob
sys.stdout.reconfigure(encoding='utf-8')
from pathlib import Path
import pandas as pd
import board_blocks as BB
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
print('hist', len(hist['d']), 'R?', 'R' in hist)
h = (OUT/'kb.html').read_text(encoding='utf-8')
s0 = h.index('<script>') + len('<script>'); s1 = h.index('</script>', s0)
S = h[s0:s1]
iC = S.index('window.__CARDS__ = ') + len('window.__CARDS__ = ')
dec = json.JSONDecoder(); _, idx = dec.raw_decode(S[iC:])
head = S[:iC+idx]
newJS = Path('_interactive.js').read_text(encoding='utf-8')
S2 = head + ';\nwindow.__OVHIST__ = ' + json.dumps(hist, ensure_ascii=False) + ';\n' + newJS
h = h[:s0] + S2 + h[s1:]
snap = json.load(open(sorted(glob.glob('../outputs/snapshot_*.json'))[-1], encoding='utf-8'))
t5 = json.load(open(KP/'t5.json', encoding='utf-8')); t4 = json.load(open(KP/'t4.json', encoding='utf-8'))
t2 = json.load(open(KP/'t2.json', encoding='utf-8')); fresh = json.load(open(KP/'fresh.json', encoding='utf-8'))
ov = BB.overview(snap, t5, t4, t2, snap.get('global_pricing') or {}, fresh)
i0 = h.index('<div class="ovwrap">'); i1_ = h.index('<div class="freshbar">', i0)
h = h[:i0] + '<div class="ovwrap">' + ov + '</div>\n' + h[i1_:]
(OUT/'kb.html').write_text(h, encoding='utf-8')
print('kb patched', len(h))
