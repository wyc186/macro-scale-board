# -*- coding: utf-8 -*-
import sys, json
sys.stdout.reconfigure(encoding='utf-8')
from pathlib import Path
js = Path('_interactive.js'); t = js.read_text(encoding='utf-8')
t = t.replace("      var W = 1000, HH = 130, L = 8, R = 70, T = 10, B = 16;",
              "      var W = 1000, HH = 160, L = 8, R = 70, T = 12, B = 18;", 1)
js.write_text(t, encoding='utf-8')
css = ('/* ovchartsbig */'
       '.ovhsvg{height:190px !important}'
       '#ovthumbsvg,#ovthumbsvg2{height:205px !important}')
h = Path('../outputs/kb.html').read_text(encoding='utf-8')
if 'ovchartsbig' not in h:
    h = h.replace('</style>', css + '\n</style>', 1)
s0 = h.index('<script>') + len('<script>'); s1 = h.index('</script>', s0)
S = h[s0:s1]
iC = S.index('window.__OVHIST__ = ') + len('window.__OVHIST__ = ')
dec = json.JSONDecoder(); _, idx = dec.raw_decode(S[iC:])
S2 = S[:iC+idx] + ';\n' + Path('_interactive.js').read_text(encoding='utf-8')
h = h[:s0] + S2 + h[s1:]
Path('../outputs/kb.html').write_text(h, encoding='utf-8')
p = Path('refresh_board.py'); r = p.read_text(encoding='utf-8')
if 'ovchartsbig' not in r:
    anchor = "    if 'ovmainbig' not in html:"
    ins = ("    if 'ovchartsbig' not in html:\n"
           "        html = html.replace('</style>', " + repr(css) + " + '\\n</style>')\n")
    if anchor in r:
        r = r.replace(anchor, ins + anchor, 1)
        p.write_text(r, encoding='utf-8'); print('refresh chartsbig css added')
print('four charts enlarged')
