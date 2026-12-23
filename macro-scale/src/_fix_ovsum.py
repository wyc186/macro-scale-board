# -*- coding: utf-8 -*-
import sys, json, glob
sys.stdout.reconfigure(encoding='utf-8')
from pathlib import Path
p = Path('board_blocks.py'); s = p.read_text(encoding='utf-8')
a = 'txt = ("六架全在（N=%d）：空 W⁻ %.2f vs 多 W⁺ %.2f，S %+.2f → 方向%s；R %.2f → %s。" % ('
b = 'txt = ("六架全部纳入加权（N=%d，非全部同向）：空 W⁻ %.2f vs 多 W⁺ %.2f，S %+.2f → 方向%s；R %.2f → %s。" % ('
if a in s: s = s.replace(a, b, 1); print('ovsum head updated')
else: print('ovsum head anchor missing')
s = s.replace('txt += " 最重的看空项：%s（%+.2f）；"', 'txt += " 加权贡献最大的看空项：%s（%+.2f）；"', 1)
s = s.replace('txt += "最大的逆势项：%s（%+.2f）。"', 'txt += "加权贡献最大的逆势项：%s（%+.2f）。"', 1)
p.write_text(s, encoding='utf-8')
# apply to kb overview
sys.path.insert(0, str(Path('.').resolve()))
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
print('overview updated in kb:', '加权贡献最大的看空项' in h)
