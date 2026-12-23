# -*- coding: utf-8 -*-
import sys, json
sys.stdout.reconfigure(encoding='utf-8')
from pathlib import Path
# JS: wider thumbnail viewBox
js = Path('_interactive.js'); t = js.read_text(encoding='utf-8')
t = t.replace("      var W = 620, HH = 140, L = 8, R = 58, T = 10, B = 16;",
              "      var W = 1000, HH = 120, L = 8, R = 70, T = 8, B = 16;", 1)
js.write_text(t, encoding='utf-8')
css = ('/* ovstack */'
       '#ovbottom{display:block}'
       '#ovthumbwrap{display:block;flex:none}'
       '.ovthumbsub{width:100%;margin:4px 0 2px}'
       '#ovthumbsvg,#ovthumbsvg2{height:112px}'
       '#ovbal6{display:grid;grid-template-columns:1fr 1fr;column-gap:34px;margin-top:10px;padding-top:10px;border-top:1px solid #e6e9ec}'
       '.ovbrow{margin:2px 0;font-size:12.5px}'
       '.ovbname{width:116px;font-size:12.5px}'
       '.ovbbar{height:12px}'
       '.ovbdot{width:12px;height:12px}'
       '.ovbval{width:56px;font-size:12.5px}'
       '.ovrow{height:150px}'
       '.ovcol{height:136px}'
       '.ovhsvg{height:110px}'
       '.ovhbox{margin:2px 0 4px}')
h = Path('../outputs/kb.html').read_text(encoding='utf-8')
if 'ovstack' not in h:
    h = h.replace('</style>', css + '\n</style>', 1)
s0 = h.index('<script>') + len('<script>'); s1 = h.index('</script>', s0)
S = h[s0:s1]
iC = S.index('window.__OVHIST__ = ') + len('window.__OVHIST__ = ')
dec = json.JSONDecoder(); _, idx = dec.raw_decode(S[iC:])
S2 = S[:iC+idx] + ';\n' + Path('_interactive.js').read_text(encoding='utf-8')
h = h[:s0] + S2 + h[s1:]
Path('../outputs/kb.html').write_text(h, encoding='utf-8')
p = Path('refresh_board.py'); r = p.read_text(encoding='utf-8')
if 'ovstack' not in r:
    anchor = "    if 'ovlegend' not in html:"
    ins = ("    if 'ovstack' not in html:\n"
           "        html = html.replace('</style>', " + repr(css) + " + '\\n</style>')\n")
    if anchor in r:
        r = r.replace(anchor, ins + anchor, 1); p.write_text(r, encoding='utf-8'); print('refresh stack css added')
print('stacked')
