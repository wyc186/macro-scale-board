# -*- coding: utf-8 -*-
import sys, json, glob
sys.stdout.reconfigure(encoding='utf-8')
from pathlib import Path
p = Path('board_blocks.py'); s = p.read_text(encoding='utf-8')
anchor = "def issues(snap, gp, dcheck, t5):\n    miss = (gp or {}).get(\"missing\") or []\n    rows = []"
new = ("def issues(snap, gp, dcheck, t5):\n    miss = (gp or {}).get(\"missing\") or []\n    rows = []\n"
       "    rows.append((\"P1\", \"六架权重是否要按层/属性调整（未定）\",\n"
       "                 \"慢层 T1/T2 是否该在总天平里占更大权重？还是结构层/快层更重？现在是按置信度加权（高1.0/中0.75/低0.5），与层无关。\"\n"
       "                 \"用户 2026-12-18 提出，尚未结论；定之前不改权重。\"))")
if anchor not in s:
    print('issues anchor missing')
else:
    s = s.replace(anchor, new, 1); p.write_text(s, encoding='utf-8')
# RULES note
rp = Path('../RULES_v1.md'); r = rp.read_text(encoding='utf-8')
note = "\n\n> **待解（2026-12-18 用户提出）**：六架天平对总天平的影响占比，是否应随层/属性调整（例如慢层 T1/T2 权重更大）？目前按置信度加权、与层无关；未定论前不改权重。\n"
if '六架天平对总天平的影响占比' not in r:
    r = r + note; rp.write_text(r, encoding='utf-8')
# regenerate ISSUES in kb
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
    print('issues updated with new item')
else:
    print('ISSUES block not found')
