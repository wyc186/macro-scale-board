# -*- coding: utf-8 -*-
import sys, json
sys.stdout.reconfigure(encoding='utf-8')
from pathlib import Path
js = Path('_interactive.js'); t = js.read_text(encoding='utf-8')
t = t.replace("      var W = 1000, HH = 120, L = 8, R = 70, T = 8, B = 16;",
              "      var W = 1000, HH = 100, L = 8, R = 70, T = 8, B = 14;", 1)
js.write_text(t, encoding='utf-8')
css = ('/* ovfit */'
       '.ovhead{height:24px}'
       '.ovrow{height:126px;margin:8px 0 4px}'
       '.ovcol{height:112px}'
       '.ovchip{font-size:11.5px;padding:1px 8px}'
       '.ovcap{font-size:12px}'
       '.ovgcap{font-size:12px}'
       '.ovgbar{height:12px;margin:12px 0 10px}'
       '.ovgticks{height:14px;font-size:10.5px}.ovghint{font-size:10.5px}'
       '#ovsum{font-size:12px;height:1.5em}'
       '#ovhist{margin-top:10px;padding-top:8px}'
       '.ovhsvg{height:84px}'
       '.ovhtitle{font-size:11.5px}'
       '.ovhctl{margin:6px 0 2px}'
       '#ovhread{font-size:11.5px}'
       '#ovthumbsvg,#ovthumbsvg2{height:84px}'
       '.ovhcap{font-size:11.5px}'
       '#ovbal6{margin-top:8px;padding-top:8px}'
       '.ovbrow{font-size:12px;margin:1px 0}'
       '.ovbname{width:108px;font-size:12px}.ovbval{width:52px;font-size:12px}'
       '.ovbbar{height:10px}.ovbdot{width:10px;height:10px}')
h = Path('../outputs/kb.html').read_text(encoding='utf-8')
if 'ovfit' not in h:
    h = h.replace('</style>', css + '\n</style>', 1)
s0 = h.index('<script>') + len('<script>'); s1 = h.index('</script>', s0)
S = h[s0:s1]
iC = S.index('window.__OVHIST__ = ') + len('window.__OVHIST__ = ')
dec = json.JSONDecoder(); _, idx = dec.raw_decode(S[iC:])
S2 = S[:iC+idx] + ';\n' + Path('_interactive.js').read_text(encoding='utf-8')
h = h[:s0] + S2 + h[s1:]
Path('../outputs/kb.html').write_text(h, encoding='utf-8')
p = Path('refresh_board.py'); r = p.read_text(encoding='utf-8')
if 'ovfit' not in r:
    anchor = "    if 'ovstack' not in html:"
    ins = ("    if 'ovfit' not in html:\n"
           "        html = html.replace('</style>', " + repr(css) + " + '\\n</style>')\n")
    if anchor in r:
        r = r.replace(anchor, ins + anchor, 1); p.write_text(r, encoding='utf-8'); print('refresh fit css added')
print('fit compact')
