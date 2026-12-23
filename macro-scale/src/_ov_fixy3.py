# -*- coding: utf-8 -*-
import sys, json
sys.stdout.reconfigure(encoding='utf-8')
from pathlib import Path
js = Path('_interactive.js'); t = js.read_text(encoding='utf-8')
t = t.replace("var _recent = H[tb.key].slice(Math.max(0, n - 1250));   // 最近约 5 年（1250 个交易日）",
              "var _recent = H[tb.key].slice(Math.max(0, n - 750));   // 最近约 3 年（750 个交易日）", 1)
t = t.replace("var mn = tb.mn, mx = tb.mx;  // 固定 y 轴（最近约 5 年）",
              "var mn = tb.mn, mx = tb.mx;  // 固定 y 轴（最近约 3 年）", 1)
js.write_text(t, encoding='utf-8')
h = Path('../outputs/kb.html').read_text(encoding='utf-8')
s0 = h.index('<script>') + len('<script>'); s1 = h.index('</script>', s0)
S = h[s0:s1]
iC = S.index('window.__OVHIST__ = ') + len('window.__OVHIST__ = ')
dec = json.JSONDecoder(); _, idx = dec.raw_decode(S[iC:])
S2 = S[:iC+idx] + ';\n' + Path('_interactive.js').read_text(encoding='utf-8')
h = h[:s0] + S2 + h[s1:]
Path('../outputs/kb.html').write_text(h, encoding='utf-8')
print('3y fixed y')
