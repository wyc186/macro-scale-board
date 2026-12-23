# -*- coding: utf-8 -*-
import sys, json
sys.stdout.reconfigure(encoding='utf-8')
from pathlib import Path
# 1) JS: bigger chart geometry
js = Path('_interactive.js'); s = js.read_text(encoding='utf-8')
s = s.replace("const W = 560, HH = 120, L = 8, R = 66, T = 9, B = 16;",
              "const W = 1000, HH = 190, L = 10, R = 92, T = 14, B = 20;", 1)
s = s.replace('fill="#9aa4ae" font-size="10"', 'fill="#9aa4ae" font-size="14"')
js.write_text(s, encoding='utf-8')
# 2) big CSS
big = ('.ovbig-ovwrap{max-width:1180px}'
       '.ovwrap{max-width:1180px}'
       '.ovhead{font-size:14px;gap:20px}'
       '.ovhead .ovr b{font-size:18px}.ovnote{font-size:12.5px}'
       '.ovrow{gap:44px;margin:16px 0 6px}'
       '.ovcol{max-width:430px;gap:6px}'
       '.ovcap{font-size:13.5px}'
       '.ovchip{font-size:13px;padding:3px 11px;border-radius:12px}'
       '.ovgwrap{width:470px}'
       '.ovgcap{font-size:13.5px}'
       '.ovgbar{height:16px;border-radius:8px;margin:22px 0 20px}'
       '.ovgdot{width:22px;height:22px;top:-3px}'
       '.ovgthr{top:-6px;bottom:-6px;width:3px}'
       '.ovgticks{font-size:12px;height:18px}'
       '.ovghint{font-size:12px}'
       '.ovread{font-size:14px;line-height:1.7}'
       '#ovhist{max-width:none;margin-top:18px}'
       '.ovhcap{font-size:13px}'
       '.ovhtitle{font-size:13px;margin:8px 0 2px}'
       '.ovhsvg{width:100%;height:200px}'
       '.ovhctl{margin-top:8px}'
       '#ovhread{font-size:13px}'
       '#ovhslider{height:22px}'
       '#ovbal6{margin-top:16px;width:100%}'
       '.ovbrow{font-size:13px;gap:12px;margin:5px 0}'
       '.ovbname{width:132px}'
       '.ovbbar{height:12px}'
       '.ovbdot{width:12px;height:12px;top:-1px}'
       '.ovbmid{top:-3px;bottom:-3px}'
       '.ovbval{width:62px;font-size:13px}')
h = Path('../outputs/kb.html').read_text(encoding='utf-8')
if 'ovbig-ovwrap' not in h:
    h = h.replace('</style>', big + '\n</style>', 1)
# sync JS into html script
s0 = h.index('<script>') + len('<script>'); s1 = h.index('</script>', s0)
S = h[s0:s1]
iC = S.index('window.__OVHIST__ = ') + len('window.__OVHIST__ = ')
dec = json.JSONDecoder(); _, idx = dec.raw_decode(S[iC:])
S2 = S[:iC+idx] + ';\n' + Path('_interactive.js').read_text(encoding='utf-8')
h = h[:s0] + S2 + h[s1:]
Path('../outputs/kb.html').write_text(h, encoding='utf-8')
# 3) refresh_board: inject big css
p = Path('refresh_board.py'); r = p.read_text(encoding='utf-8')
if 'ovbig-ovwrap' not in r:
    anchor = "    js = (SRC / \"_interactive.js\").read_text(encoding=\"utf-8\")"
    ins = ("    if 'ovbig-ovwrap' not in html:\n"
           "        html = html.replace('</style>', " + repr(big) + " + '\\n</style>')\n")
    if anchor in r:
        r = r.replace(anchor, ins + anchor, 1)
        p.write_text(r, encoding='utf-8'); print('refresh_board big css added')
    else:
        print('refresh anchor missing')
print('done')
