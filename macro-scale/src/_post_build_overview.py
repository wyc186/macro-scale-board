# -*- coding: utf-8 -*-
import sys, json, glob
sys.stdout.reconfigure(encoding='utf-8')
from pathlib import Path
import board_blocks as BB
OUT = Path('../outputs').resolve(); KP = OUT/'kp'
snap = json.load(open(sorted(glob.glob('../outputs/snapshot_*.json'))[-1], encoding='utf-8'))
t5 = json.load(open(KP/'t5.json', encoding='utf-8')); t4 = json.load(open(KP/'t4.json', encoding='utf-8'))
t2 = json.load(open(KP/'t2.json', encoding='utf-8')); fresh = json.load(open(KP/'fresh.json', encoding='utf-8'))
h = (OUT/'kb.html').read_text(encoding='utf-8')
ov = BB.overview(snap, t5, t4, t2, snap.get('global_pricing') or {}, fresh)
i0 = h.index('<div class="ovwrap">'); i1 = h.index('<div class="freshbar">', i0)
h = h[:i0] + '<div class="ovwrap">' + ov + '</div>\n' + h[i1:]
(OUT/'kb.html').write_text(h, encoding='utf-8')
print('overview updated; ovnote present:', '六架全部纳入加权' in h)
