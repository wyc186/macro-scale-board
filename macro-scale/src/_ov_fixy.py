# -*- coding: utf-8 -*-
import sys, json
sys.stdout.reconfigure(encoding='utf-8')
from pathlib import Path
js = Path('_interactive.js'); t = js.read_text(encoding='utf-8')
old = """      var vals = H[tb.key].slice(a, b + 1);
      var mn = Math.min.apply(null, vals), mx = Math.max.apply(null, vals);
      if (mx - mn < 1e-6) mx = mn + 1;"""
new = """      var vals = H[tb.key].slice(a, b + 1);
      if (tb.mn === undefined){
        tb.mn = Math.min.apply(null, H[tb.key]);
        tb.mx = Math.max.apply(null, H[tb.key]);
        if (tb.mx - tb.mn < 1e-6) tb.mx = tb.mn + 1;
      }
      var mn = tb.mn, mx = tb.mx;  // 固定 y 轴（全历史）"""
if old in t:
    t = t.replace(old, new, 1); js.write_text(t, encoding='utf-8'); print('fixed y-axis')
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
