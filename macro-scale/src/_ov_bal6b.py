# -*- coding: utf-8 -*-
import sys, json, re, glob
sys.stdout.reconfigure(encoding='utf-8')
from pathlib import Path
import pandas as pd
import board_blocks as BB
OUT = Path('../outputs').resolve(); KP = OUT/'kp'; ROOT = OUT.parent
# ---- refresh_board: STEPS + hist merge ----
p = Path('refresh_board.py'); s = p.read_text(encoding='utf-8')
if 'export_hist_balances.py' not in s:
    s = s.replace('"export_fresh.py",', '"export_fresh.py", "export_hist_balances.py",', 1)
if 'hist_balances.json' not in s:
    old = '''        _hist = {"d": [x.strftime("%Y-%m-%d") for x in _df.index],
                 "sh": [round(float(v), 2) for v in _df["sh"]],
                 "spx": [round(float(v), 2) for v in _df["spx"]]}'''
    new = '''        _hist = {"d": [x.strftime("%Y-%m-%d") for x in _df.index],
                 "sh": [round(float(v), 2) for v in _df["sh"]],
                 "spx": [round(float(v), 2) for v in _df["spx"]]}
        _hb = json.loads((KP / "hist_balances.json").read_text(encoding="utf-8"))
        _pos = {x: i for i, x in enumerate(_hb["d"])}
        for _k in ["T1", "T2", "T3", "T4", "T5", "T6"]:
            _hist[_k] = [_hb[_k][_pos[x]] if x in _pos else None for x in _hist["d"]]'''
    if old not in s:
        print('hist anchor not found')
    else:
        s = s.replace(old, new, 1)
p.write_text(s, encoding='utf-8')
print('refresh_board hist merge:', 'hist_balances.json' in s)
# ---- compute sh/spx + T hist for current html ----
i1 = pd.read_pickle(ROOT/"data"/"raw"/"index"/"sh000001.pkl")["close"]
i2 = pd.read_pickle(ROOT/"data"/"raw"/"index"/"US_INX.pkl")["close"]
i1.index = pd.to_datetime(i1.index); i2.index = pd.to_datetime(i2.index)
df = pd.DataFrame({"sh": i1, "spx": i2}).dropna().tail(750)
hist = {"d": [x.strftime("%Y-%m-%d") for x in df.index],
        "sh": [round(float(v), 2) for v in df["sh"]],
        "spx": [round(float(v), 2) for v in df["spx"]]}
hb = json.loads((KP/"hist_balances.json").read_text(encoding="utf-8"))
pos = {x: i for i, x in enumerate(hb["d"])}
for k in ["T1","T2","T3","T4","T5","T6"]:
    hist[k] = [hb[k][pos[x]] if x in pos else None for x in hist["d"]]
# ---- patch html script ----
h = (OUT/'kb.html').read_text(encoding='utf-8')
s0 = h.index('<script>') + len('<script>'); s1 = h.index('</script>', s0)
S = h[s0:s1]
iC = S.index('window.__CARDS__ = ') + len('window.__CARDS__ = ')
dec = json.JSONDecoder(); _, idx = dec.raw_decode(S[iC:])
head = S[:iC+idx]
newJS = Path('_interactive.js').read_text(encoding='utf-8')
S2 = head + ';\nwindow.__OVHIST__ = ' + json.dumps(hist, ensure_ascii=False) + ';\n' + newJS
h = h[:s0] + S2 + h[s1:]
# ---- CSS ----
if '.ovbrow{' not in h:
    css = ('#ovbal6{margin-top:8px;max-width:660px}'
           '.ovbrow{display:flex;align-items:center;gap:8px;margin:3px 0;font-size:11.5px}'
           '.ovbname{width:96px;color:#3d4852;white-space:nowrap}'
           '.ovbbar{position:relative;flex:1;height:8px;border-radius:4px;background:linear-gradient(90deg,#f6e3dd,#eef1f3 50%,#dcebe2)}'
           '.ovbmid{position:absolute;left:50%;top:-2px;bottom:-2px;width:1px;background:#c3cbd3}'
           '.ovbdot{position:absolute;top:0;width:8px;height:8px;border-radius:50%;background:#1f4c5f;transform:translateX(-50%);transition:left .12s}'
           '.ovbval{width:46px;text-align:right;font-variant-numeric:tabular-nums;color:#6b7480}')
    h = h.replace('</style>', css + '\n</style>')
# ---- regenerate overview, findings+issues ----
snap = json.load(open(sorted(glob.glob('../outputs/snapshot_*.json'))[-1], encoding='utf-8'))
t5 = json.load(open(KP/'t5.json', encoding='utf-8')); t4 = json.load(open(KP/'t4.json', encoding='utf-8'))
t2 = json.load(open(KP/'t2.json', encoding='utf-8')); fresh = json.load(open(KP/'fresh.json', encoding='utf-8'))
ov = BB.overview(snap, t5, t4, t2, snap.get('global_pricing') or {}, fresh)
i0 = h.index('<div class="ovwrap">'); i1_ = h.index('<div class="freshbar">', i0)
h = h[:i0] + '<div class="ovwrap">' + ov + '</div>\n' + h[i1_:]
try:
    dcheck = json.loads((KP/'data_check.json').read_text(encoding='utf-8'))
except Exception:
    dcheck = None
gp = snap.get('global_pricing') or {}
fi = h.find('<div class="sec"><span class="lab">FINDINGS</span>')
di = h.find('<div class="desc" style="margin-top:22px">')
if fi >= 0 and di > fi:
    h = h[:fi] + BB.findings(snap, t5, t4, t2, gp) + BB.issues(snap, gp, dcheck, t5) + h[di:]
(OUT/'kb.html').write_text(h, encoding='utf-8')
print('kb html fully patched')
