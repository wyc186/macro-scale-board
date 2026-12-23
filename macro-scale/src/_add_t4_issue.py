# -*- coding: utf-8 -*-
import sys, json, glob
sys.stdout.reconfigure(encoding='utf-8')
from pathlib import Path
p = Path('board_blocks.py'); s = p.read_text(encoding='utf-8')
anchor = "    rows.append((\"P1\", \"六架权重是否要按层/属性调整（未定）\","
new = ("    rows.append((\"P2\", \"T4 是分位档，'大幅下滑'仍可能是 +1（2026-07 案例）\",\n"
       "                 \"T4 三项都是'滚动 1250 日分位 ≥75 → +1 / ≤25 → −1'的档位分；7/15 ETF 5日净流入/市值 从 15.3% 掉到 5.69%，但分位仍 97.6 → 仍 +1；\"\n"
       "                 \"融资买入占比分位 90.8、新发分位 76.2 也都 +1 → T4=+1.0。到 8/5 flow 分位 34.8 才掉到 0.3。\"\n"
       "                 \"待定：是否把 T4 改连续分位或加'变化'项。\"))\n"
       "    " + anchor.strip())
if anchor not in s:
    print('anchor missing')
else:
    s = s.replace(anchor, new, 1); p.write_text(s, encoding='utf-8')
    print('T4 issue added')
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
    print('issues updated')
