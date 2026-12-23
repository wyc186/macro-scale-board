# -*- coding: utf-8 -*-
import sys
sys.stdout.reconfigure(encoding='utf-8')
from pathlib import Path
p = Path('board_blocks.py'); s = p.read_text(encoding='utf-8')
a = '六架全部进共振 · 天平：左空右多（橙线＝单边线 R 0.833）'
b = '六架全部纳入加权（≠六架同向）· 左空右多 · 橙线＝单边线 R 0.833 · R=max(W⁺,W⁻)/(W⁺+W⁻)'
if a in s:
    s = s.replace(a, b, 1); print('ovnote updated')
else:
    print('ovnote anchor missing')
c = '此条＝方向化：左=空、右=多；橙线＝单边线（R 0.833）'
d = '此条＝方向化：左=空、右=多；橙线＝单边线（R 0.833）；黑点 = (S+1)/2，S=(W⁺−W⁻)/(W⁺+W⁻)'
if c in s:
    s = s.replace(c, d, 1); print('ovghint updated')
else:
    print('ovghint anchor missing')
p.write_text(s, encoding='utf-8')
