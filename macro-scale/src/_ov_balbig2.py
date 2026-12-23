# -*- coding: utf-8 -*-
import sys
sys.stdout.reconfigure(encoding='utf-8')
from pathlib import Path
css = ('/* ovbalbig2 */'
       '#ovbal6{grid-template-columns:1fr 1fr 1fr;column-gap:28px;margin-top:8px;padding-top:8px}'
       '.ovbrow{font-size:13.5px;margin:5px 0;gap:10px}'
       '.ovbname{width:112px;font-size:13.5px;color:#1f3c48}'
       '.ovbbar{height:16px;border-radius:8px}'
       '.ovbdot{width:16px;height:16px;top:0;box-shadow:0 0 0 2px #fff}'
       '.ovbval{width:58px;font-size:13.5px;font-weight:600}'
       '.ovrow{height:118px;margin:6px 0 4px}'
       '.ovcol{height:104px}'
       '.ovhsvg{height:78px}'
       '#ovthumbsvg,#ovthumbsvg2{height:80px}'
       '#ovhist{margin-top:8px;padding-top:6px}'
       '.ovhctl{margin:4px 0 2px}')
h = Path('../outputs/kb.html').read_text(encoding='utf-8')
if 'ovbalbig2' not in h:
    h = h.replace('</style>', css + '\n</style>', 1)
    Path('../outputs/kb.html').write_text(h, encoding='utf-8')
p = Path('refresh_board.py'); r = p.read_text(encoding='utf-8')
if 'ovbalbig2' not in r:
    anchor = "    if 'ovfit' not in html:"
    ins = ("    if 'ovbalbig2' not in html:\n"
           "        html = html.replace('</style>', " + repr(css) + " + '\\n</style>')\n")
    if anchor in r:
        r = r.replace(anchor, ins + anchor, 1)
        p.write_text(r, encoding='utf-8'); print('refresh balbig2 css added')
print('balances enlarged, 3 cols x 2 rows')
