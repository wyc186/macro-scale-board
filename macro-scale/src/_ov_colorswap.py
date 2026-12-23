# -*- coding: utf-8 -*-
import sys, json
sys.stdout.reconfigure(encoding='utf-8')
from pathlib import Path
js = Path('_interactive.js'); t = js.read_text(encoding='utf-8')
old = "val.style.color = v >= 0.10 ? '#1f7a4d' : (v <= -0.10 ? '#b4513c' : '#6b7480');"
new = "val.style.color = v >= 0.10 ? '#b4513c' : (v <= -0.10 ? '#1f7a4d' : '#6b7480');"
if old in t:
    t = t.replace(old, new, 1); js.write_text(t, encoding='utf-8'); print('sub-balance value colors swapped')
else:
    print('value color anchor missing')
css = ('/* ovcolorswap */'
       '.ovchip.neg{color:#1f7a4d !important;border-color:#cfe4d7 !important;background:#f0f8f3 !important}'
       '.ovchip.pos{color:#b4513c !important;border-color:#f0cfc8 !important;background:#fbf1ee !important}'
       '.ovbbar{background:linear-gradient(90deg,#d9ecdf,#eef1f3 50%,#f6ddd7) !important}')
h = Path('../outputs/kb.html').read_text(encoding='utf-8')
if 'ovcolorswap' not in h:
    h = h.replace('</style>', css + '\n</style>', 1)
s0 = h.index('<script>') + len('<script>'); s1 = h.index('</script>', s0)
S = h[s0:s1]
iC = S.index('window.__OVHIST__ = ') + len('window.__OVHIST__ = ')
dec = json.JSONDecoder(); _, idx = dec.raw_decode(S[iC:])
S2 = S[:iC+idx] + ';\n' + Path('_interactive.js').read_text(encoding='utf-8')
h = h[:s0] + S2 + h[s1:]
Path('../outputs/kb.html').write_text(h, encoding='utf-8')
p = Path('refresh_board.py'); r = p.read_text(encoding='utf-8')
if 'ovcolorswap' not in r:
    anchor = "    if 'ovhlg' not in html:"
    ins = ("    if 'ovcolorswap' not in html:\n"
           "        html = html.replace('</style>', " + repr(css) + " + '\\n</style>')\n")
    if anchor in r:
        r = r.replace(anchor, ins + anchor, 1); p.write_text(r, encoding='utf-8'); print('refresh colorswap css added')
print('global red/green unified')
