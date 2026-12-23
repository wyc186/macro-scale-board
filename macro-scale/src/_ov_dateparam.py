# -*- coding: utf-8 -*-
import sys, json
sys.stdout.reconfigure(encoding='utf-8')
from pathlib import Path
js = Path('_interactive.js'); t = js.read_text(encoding='utf-8')
old = "  slider.max = n - 1; slider.value = n - 1;"
new = ("  slider.max = n - 1; slider.value = n - 1;\n"
       "  try { var _q = new URLSearchParams(location.search).get('d');\n"
       "    if (_q){ var _qi = H.d.indexOf(_q); if (_qi >= 0) slider.value = _qi; } } catch (e) {}")
if old not in t:
    print('init caml anchor missing')
else:
    t = t.replace(old, new, 1)
t = t.replace("  setIdx(n - 1);\n  if (up6) up6(n - 1);\n  if (typeof upAll === 'function') upAll(n - 1);\n  drawThumb(n - 1);\n}",
              "  var _i0 = +slider.value;\n  setIdx(_i0);\n  if (up6) up6(_i0);\n  if (typeof upAll === 'function') upAll(_i0);\n  drawThumb(_i0);\n}", 1)
js.write_text(t, encoding='utf-8')
h = Path('../outputs/kb.html').read_text(encoding='utf-8')
s0 = h.index('<script>') + len('<script>'); s1 = h.index('</script>', s0)
S = h[s0:s1]
iC = S.index('window.__OVHIST__ = ') + len('window.__OVHIST__ = ')
dec = json.JSONDecoder(); _, idx = dec.raw_decode(S[iC:])
S2 = S[:iC+idx] + ';\n' + Path('_interactive.js').read_text(encoding='utf-8')
h = h[:s0] + S2 + h[s1:]
Path('../outputs/kb.html').write_text(h, encoding='utf-8')
print('date param added')
