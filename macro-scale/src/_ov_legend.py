# -*- coding: utf-8 -*-
import sys, json
sys.stdout.reconfigure(encoding='utf-8')
from pathlib import Path
p = Path('board_blocks.py'); s = p.read_text(encoding='utf-8')
old = "'<div class=\"ovghint\">左端＝多空完全对冲；右端＝所有天平同向</div>'"
new = "'<div class=\"ovghint\">此条＝共振度 R（0.5 完全对冲 → 1.0 单边）；两侧：左=空，右=多（与子天平红/绿一致）</div>'"
if old not in s:
    print('hint anchor missing')
else:
    s = s.replace(old, new, 1); p.write_text(s, encoding='utf-8')
css = ('/* ovlegend */'
       '.ovgbar{background:linear-gradient(90deg,#f4f6f8,#e8edf2,#f4f6f8) !important}'
       '.ovgthr{background:#c98a1e !important;opacity:.9 !important}'
       '.ovghint{color:#6b7480 !important}')
h = Path('../outputs/kb.html').read_text(encoding='utf-8')
if 'ovlegend' not in h:
    h = h.replace('</style>', css + '\n</style>', 1)
sys.path.insert(0, str(Path('.').resolve()))
import board_blocks as BB
snap = json.load(open(sorted(Path('../outputs').glob('snapshot_*.json'))[-1], encoding='utf-8'))
KP = Path('../outputs/kp')
t5 = json.load(open(KP/'t5.json', encoding='utf-8')); t4 = json.load(open(KP/'t4.json', encoding='utf-8'))
t2 = json.load(open(KP/'t2.json', encoding='utf-8')); fresh = json.load(open(KP/'fresh.json', encoding='utf-8'))
ov = BB.overview(snap, t5, t4, t2, snap.get('global_pricing') or {}, fresh)
i0 = h.index('<div class="ovwrap">'); i1_ = h.index('<div class="freshbar">', i0)
h = h[:i0] + '<div class="ovwrap">' + ov + '</div>\n' + h[i1_:]
Path('../outputs/kb.html').write_text(h, encoding='utf-8')
p = Path('refresh_board.py'); r = p.read_text(encoding='utf-8')
if 'ovlegend' not in r:
    anchor = "    if 'ovbalcol' not in html:"
    ins = ("    if 'ovlegend' not in html:\n"
           "        html = html.replace('</style>', " + repr(css) + " + '\\n</style>')\n")
    if anchor in r:
        r = r.replace(anchor, ins + anchor, 1); p.write_text(r, encoding='utf-8'); print('refresh legend css added')
print('gauge clarified')
