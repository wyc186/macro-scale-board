# -*- coding: utf-8 -*-
import sys
sys.stdout.reconfigure(encoding='utf-8')
from pathlib import Path
p = Path('board_blocks.py'); s = p.read_text(encoding='utf-8')
old = """    mid = ('<div class="ovmidwrap"><div class="ovbeam2" style="--ang:%.1fdeg"></div>'
           '<div class="ovtri"></div></div>' % ang)"""
new = """    _pct = max(0.0, min(1.0, (R - 0.5) / 0.5)) * 100.0
    _thr = (0.833 - 0.5) / 0.5 * 100.0
    mid = ('<div class="ovgwrap">'
           '<div class="ovgcap">共振度 R <b>%.2f</b> · 方向%s · 距单边线 %.2f</div>'
           '<div class="ovgbar"><span class="ovgthr" style="left:%.1f%%"></span>'
           '<span class="ovgdot" style="left:%.1f%%"></span></div>'
           '<div class="ovgticks"><span style="left:0%%">0.50</span>'
           '<span style="left:33.3%%">0.667</span><span style="left:66.7%%">0.833 单边线</span>'
           '<span style="left:100%%">1.00</span></div>'
           '<div class="ovghint">左端＝多空完全对冲；右端＝所有天平同向</div>'
           '</div>' % (R, "看空" if D == -1 else ("看多" if D == 1 else "中性"),
                       max(0.833 - R, 0.0), _thr, _pct))"""
if old not in s:
    print('mid block not found')
else:
    s = s.replace(old, new, 1)
s = s.replace('六架全部进共振 · 天平按 W⁻/W⁺ 加权摆动（杆动、字不动）',
              '六架全部进共振 · 天平刻度：0.5 完全对冲 → 1.0 单边（红标 0.833 单边线）')
p.write_text(s, encoding='utf-8')
print('gauge written')
