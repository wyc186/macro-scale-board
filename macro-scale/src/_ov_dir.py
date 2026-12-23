# -*- coding: utf-8 -*-
import sys, json
sys.stdout.reconfigure(encoding='utf-8')
from pathlib import Path
p = Path('board_blocks.py'); s = p.read_text(encoding='utf-8')
# header note
s = s.replace('六架全部进共振 · 天平刻度：0.5 完全对冲 → 1.0 单边（红标 0.833 单边线）',
              '六架全部进共振 · 天平：左空右多（橙线＝单边线 R 0.833）', 1)
# gauge block
a = s.index("    _pct = max(0.0, min(1.0, (R - 0.5) / 0.5)) * 100.0")
b = s.index("    hist = ('<div id=\"ovhist\"", a)
new = '''    _tot = Wp + Wm
    _snorm = ((Wp - Wm) / _tot) if _tot else 0.0   # -1(全空) .. +1(全多)
    _pos = (_snorm + 1.0) / 2.0 * 100.0            # 左=空、右=多
    mid = ('<div class="ovgwrap">'
           '<div class="ovgcap" id="ovgcap">共振度 R <b>%.2f</b> · 方向%s · 距单边线 %.2f</div>'
           '<div class="ovgbar"><span class="ovgthr" style="left:16.7%%"></span>'
           '<span class="ovgthr" style="left:83.3%%"></span>'
           '<span class="ovgdot" id="ovgdot" style="left:%.1f%%"></span></div>'
           '<div class="ovgticks"><span style="left:0%%">空·单边</span>'
           '<span style="left:50%%">对冲</span><span style="left:100%%">多·单边</span></div>'
           '<div class="ovghint">此条＝方向化：左=空、右=多；橙线＝单边线（R 0.833）</div>'
           '</div>' % (R, "看空" if D == -1 else ("看多" if D == 1 else "中性"),
                       max(0.833 - R, 0.0), _pos))
'''
s = s[:a] + new + s[b:]
p.write_text(s, encoding='utf-8')
# JS: dot position = signed
js = Path('_interactive.js'); t = js.read_text(encoding='utf-8')
old = "    var dot = el('ovgdot'); if (dot) dot.style.left = (((R - 0.5) / 0.5) * 100).toFixed(1) + '%';"
newjs = "    var dot = el('ovgdot'); if (dot) dot.style.left = ((((D > 0 ? 1 : (D < 0 ? -1 : 0)) * (2 * R - 1)) + 1) / 2 * 100).toFixed(1) + '%';"
if old not in t:
    print('JS dot anchor missing')
else:
    t = t.replace(old, newjs, 1); js.write_text(t, encoding='utf-8')
# patch kb
h = Path('../outputs/kb.html').read_text(encoding='utf-8')
s0 = h.index('<script>') + len('<script>'); s1 = h.index('</script>', s0)
S = h[s0:s1]
iC = S.index('window.__OVHIST__ = ') + len('window.__OVHIST__ = ')
dec = json.JSONDecoder(); _, idx = dec.raw_decode(S[iC:])
S2 = S[:iC+idx] + ';\n' + Path('_interactive.js').read_text(encoding='utf-8')
h = h[:s0] + S2 + h[s1:]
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
print('gauge direction fixed')
