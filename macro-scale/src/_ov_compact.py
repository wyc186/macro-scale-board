# -*- coding: utf-8 -*-
import sys, json
sys.stdout.reconfigure(encoding='utf-8')
from pathlib import Path
# JS: chart geometry for side-by-side
js = Path('_interactive.js'); s = js.read_text(encoding='utf-8')
s = s.replace("const W = 1000, HH = 190, L = 10, R = 92, T = 14, B = 20;",
              "const W = 640, HH = 170, L = 8, R = 70, T = 12, B = 18;", 1)
s = s.replace('fill="#9aa4ae" font-size="14"', 'fill="#9aa4ae" font-size="12"')
js.write_text(s, encoding='utf-8')
css = ('/* ovcompact */'
       '.ovhead{height:26px}'
       '.ovrow{height:182px;margin:12px 0 8px}'
       '.ovcol{height:166px;gap:3px}'
       '.ovchip{font-size:12px;padding:2px 9px;border-radius:11px;margin:0}'
       '.ovcap{font-size:12.5px}'
       '.ovgwrap{width:440px}'
       '.ovgcap{font-size:12.5px}'
       '.ovgbar{height:13px;margin:16px 0 14px}'
       '.ovgdot{width:19px;height:19px;top:-3px}'
       '.ovgticks{font-size:11px;height:15px}.ovghint{font-size:11px}'
       '#ovsum{font-size:12.5px;height:1.6em;margin-top:4px}'
       '#ovhist{margin-top:16px;padding-top:12px}'
       '.ovhcap{font-size:12px;margin:0 0 2px}'
       '#ovhcharts{display:flex;gap:18px;align-items:flex-start}'
       '.ovhbox{flex:1 1 0;margin:4px 0 6px}'
       '.ovhtitle{font-size:12px;margin:2px 0 1px}'
       '.ovhsvg{height:165px}'
       '.ovhctl{margin:8px 0 4px}'
       '#ovhread{font-size:12px}'
       '#ovbal6{margin-top:16px;padding-top:12px;display:grid;grid-template-columns:1fr 1fr;column-gap:30px}'
       '.ovbrow{font-size:12px;gap:8px;margin:3px 0}'
       '.ovbname{width:104px}'
       '.ovbbar{height:9px}'
       '.ovbdot{width:9px;height:9px;top:0}'
       '.ovbval{width:52px;font-size:12px}')
h = Path('../outputs/kb.html').read_text(encoding='utf-8')
if 'ovcompact' not in h:
    h = h.replace('</style>', css + '\n</style>', 1)
s0 = h.index('<script>') + len('<script>'); s1 = h.index('</script>', s0)
S = h[s0:s1]
iC = S.index('window.__OVHIST__ = ') + len('window.__OVHIST__ = ')
dec = json.JSONDecoder(); _, idx = dec.raw_decode(S[iC:])
S2 = S[:iC+idx] + ';\n' + Path('_interactive.js').read_text(encoding='utf-8')
h = h[:s0] + S2 + h[s1:]
Path('../outputs/kb.html').write_text(h, encoding='utf-8')
p = Path('refresh_board.py'); r = p.read_text(encoding='utf-8')
if 'ovcompact' not in r:
    anchor = "    if 'ovfixheight' not in html:"
    ins = ("    if 'ovcompact' not in html:\n"
           "        html = html.replace('</style>', " + repr(css) + " + '\\n</style>')\n")
    if anchor in r:
        r = r.replace(anchor, ins + anchor, 1)
        p.write_text(r, encoding='utf-8'); print('refresh compact css added')
print('compact applied')
