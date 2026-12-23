# -*- coding: utf-8 -*-
import sys, json
sys.stdout.reconfigure(encoding='utf-8')
from pathlib import Path
js = Path('_interactive.js'); t = js.read_text(encoding='utf-8')
# main charts svg: add class so CSS height applies
old = "'<svg data-k=\"' + cc.k + '\" viewBox=\"0 0 ' + W + ' ' + HH + '\" preserveAspectRatio=\"none\">'"
new = "'<svg class=\"ovhsvg\" data-k=\"' + cc.k + '\" viewBox=\"0 0 ' + W + ' ' + HH + '\" preserveAspectRatio=\"none\">'"
if old in t:
    t = t.replace(old, new, 1); print('main svg class added')
else:
    print('main svg anchor missing')
# thumb geometry HH 100 -> 130
t = t.replace("      var W = 1000, HH = 100, L = 8, R = 70, T = 8, B = 14;",
              "      var W = 1000, HH = 130, L = 8, R = 70, T = 10, B = 16;", 1)
js.write_text(t, encoding='utf-8')
css = ('/* ovfinal */'
       '.ovhsvg{height:54px !important}'
       '#ovthumbsvg,#ovthumbsvg2{height:160px !important}')
h = Path('../outputs/kb.html').read_text(encoding='utf-8')
if 'ovfinal' not in h:
    h = h.replace('</style>', css + '\n</style>', 1)
s0 = h.index('<script>') + len('<script>'); s1 = h.index('</script>', s0)
S = h[s0:s1]
iC = S.index('window.__OVHIST__ = ') + len('window.__OVHIST__ = ')
dec = json.JSONDecoder(); _, idx = dec.raw_decode(S[iC:])
S2 = S[:iC+idx] + ';\n' + Path('_interactive.js').read_text(encoding='utf-8')
h = h[:s0] + S2 + h[s1:]
Path('../outputs/kb.html').write_text(h, encoding='utf-8')
p = Path('refresh_board.py'); r = p.read_text(encoding='utf-8')
if 'ovfinal' not in r:
    anchor = "    if 'ovfix2' not in html:"
    ins = ("    if 'ovfinal' not in html:\n"
           "        html = html.replace('</style>', " + repr(css) + " + '\\n</style>')\n")
    if anchor in r:
        r = r.replace(anchor, ins + anchor, 1)
        p.write_text(r, encoding='utf-8'); print('refresh final css added')
print('thumbnails tall')
