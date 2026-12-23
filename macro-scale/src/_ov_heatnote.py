# -*- coding: utf-8 -*-
import sys, json
sys.stdout.reconfigure(encoding='utf-8')
from pathlib import Path
js = Path('_interactive.js'); t = js.read_text(encoding='utf-8')
old = "' · 深浅=力度 |2R−1| · 点任意一天 → 上方全部联动</div><div class=\"ovheat-grid\">';"
new = "' · 深浅=力度 |2R−1| · 点任意一天 → 上方全部联动<br><span style=\"color:#b4513c\">注意：这是模型方向（历史近似回算，12M IC≈0，历史上红色日后反而略偏涨）</span></div><div class=\"ovheat-grid\">';"
if old in t:
    t = t.replace(old, new, 1); js.write_text(t, encoding='utf-8'); print('heat note added')
else:
    print('anchor missing')
h = Path('../outputs/kb.html').read_text(encoding='utf-8')
s0 = h.index('<script>') + len('<script>'); s1 = h.index('</script>', s0)
S = h[s0:s1]
iC = S.index('window.__OVHIST__ = ') + len('window.__OVHIST__ = ')
dec = json.JSONDecoder(); _, idx = dec.raw_decode(S[iC:])
S2 = S[:iC+idx] + ';\n' + Path('_interactive.js').read_text(encoding='utf-8')
h = h[:s0] + S2 + h[s1:]
Path('../outputs/kb.html').write_text(h, encoding='utf-8')
print('synced')
