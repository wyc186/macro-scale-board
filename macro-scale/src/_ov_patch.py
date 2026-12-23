# -*- coding: utf-8 -*-
import sys, json, glob
sys.stdout.reconfigure(encoding='utf-8')
from pathlib import Path
import board_blocks as BB
OUT = Path('../outputs').resolve(); KP = OUT/'kp'
snap = json.load(open(sorted(glob.glob('../outputs/snapshot_*.json'))[-1], encoding='utf-8'))
t5 = json.load(open(KP/'t5.json', encoding='utf-8'))
t4 = json.load(open(KP/'t4.json', encoding='utf-8'))
t2 = json.load(open(KP/'t2.json', encoding='utf-8'))
fresh = json.load(open(KP/'fresh.json', encoding='utf-8'))
ov = BB.overview(snap, t5, t4, t2, snap.get('global_pricing') or {}, fresh)
h = (OUT/'kb.html').read_text(encoding='utf-8')
i0 = h.index('<div class="ovwrap">')
i1 = h.index('<div class="freshbar">', i0)
h = h[:i0] + '<div class="ovwrap">' + ov + '</div>\n' + h[i1:]
CSS = ('.ovrow{display:flex;align-items:center;justify-content:center;gap:28px;margin:10px 0 4px}'
       '.ovcol{display:flex;flex-direction:column;gap:4px;max-width:330px}'
       '.ovleft{align-items:flex-end}.ovright{align-items:flex-start}'
       '.ovbeam2{width:170px;height:6px;background:#b9c2ca;border-radius:3px;transform-origin:50% 50%;animation:ovswing2 1.4s cubic-bezier(.2,.8,.2,1) .15s both}'
       '@keyframes ovswing2{0%{transform:rotate(0deg)}55%{transform:rotate(calc(var(--ang) * 1.18))}100%{transform:rotate(var(--ang))}}'
       '.ovmidwrap{display:flex;flex-direction:column;align-items:center}'
       '.ovtri{width:0;height:0;border-left:12px solid transparent;border-right:12px solid transparent;border-bottom:18px solid #c3cbd3;margin-top:3px}')
if 'ovswing2' not in h:
    h = h.replace('</style>', CSS + '\n</style>')
(OUT/'kb.html').write_text(h, encoding='utf-8')
print('overview patched into kb.html')
