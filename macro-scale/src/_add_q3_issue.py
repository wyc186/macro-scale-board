# -*- coding: utf-8 -*-
import sys, json, glob
sys.stdout.reconfigure(encoding='utf-8')
from pathlib import Path
p = Path('board_blocks.py'); s = p.read_text(encoding='utf-8')
anchor = "    rows.append((\"P2\", \"T4 是分位档"
new = ("    rows.append((\"P1\", \"六架是否存在“先验→后验”的顺序（未定）\",\n"
       "                 \"用户 2026-12-18：不只是权重——慢层先给先验（regime/估值），结构层（杠杆/资金）修正似然，快层（商品/全球定价）做后验更新。\"\n"
       "                 \"现在线性加权对顺序完全不敏感；要体现顺序需非交换模型（分层先验→似然→后验，或否决/缩放规则），属新规则，先写规则再回测。\"))\n"
       "    " + anchor.strip())
if anchor not in s:
    print('anchor missing')
else:
    s = s.replace(anchor, new, 1); p.write_text(s, encoding='utf-8'); print('Q3 issue added')
h = Path('../outputs/kb.html').read_text(encoding='utf-8')
sys.path.insert(0, str(Path('.').resolve()))
import board_blocks as BB
OUT = Path('../outputs').resolve(); KP = OUT/'kp'
snap = json.load(open(sorted(glob.glob('../outputs/snapshot_*.json'))[-1], encoding='utf-8'))
t5 = json.load(open(KP/'t5.json', encoding='utf-8')); t4 = json.load(open(KP/'t4.json', encoding='utf-8'))
t2 = json.load(open(KP/'t2.json', encoding='utf-8'))
gp = snap.get('global_pricing') or {}
dcheck = json.loads((KP/'data_check.json').read_text(encoding='utf-8'))
fi = h.find('<div data-slot="ISSUES">'); di = h.find('<div class="desc" style="margin-top:22px">')
if fi >= 0 and di > fi:
    h = h[:fi] + '<div data-slot="ISSUES">' + BB.findings(snap, t5, t4, t2, gp) + BB.issues(snap, gp, dcheck, t5) + '</div>' + h[di:]
    Path('../outputs/kb.html').write_text(h, encoding='utf-8')
    print('dashboard issues updated')
