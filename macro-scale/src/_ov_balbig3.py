# -*- coding: utf-8 -*-
import sys
sys.stdout.reconfigure(encoding='utf-8')
from pathlib import Path
css = ('/* ovbalbig3 */'
       '#ovbal6{grid-template-columns:1fr 1fr;column-gap:36px;margin-top:8px;padding-top:8px}'
       '.ovbrow{font-size:13.5px;margin:3px 0;gap:10px}'
       '.ovbname{width:120px;font-size:13.5px;color:#1f3c48}'
       '.ovbbar{height:15px;border-radius:8px;background:linear-gradient(90deg,#f3dcd6,#eef1f3 50%,#d6ebdf) !important}'
       '.ovbdot{width:15px;height:15px;top:0;box-shadow:0 0 0 2px #fff}'
       '.ovbval{width:58px;font-size:13.5px;font-weight:600}'
       '.ovrow{height:122px}'
       '.ovcol{height:110px}'
       '.ovhsvg{height:70px}'
       '#ovthumbsvg,#ovthumbsvg2{height:76px}')
h = Path('../outputs/kb.html').read_text(encoding='utf-8')
if 'ovbalbig3' not in h:
    h = h.replace('</style>', css + '\n</style>', 1)
    Path('../outputs/kb.html').write_text(h, encoding='utf-8')
p = Path('refresh_board.py'); r = p.read_text(encoding='utf-8')
if 'ovbalbig3' not in r:
    anchor = "    if 'ovbalbig2' not in html:"
    ins = ("    if 'ovbalbig3' not in html:\n"
           "        html = html.replace('</style>', " + repr(css) + " + '\\n</style>')\n")
    if anchor in r:
        r = r.replace(anchor, ins + anchor, 1)
        p.write_text(r, encoding='utf-8'); print('refresh balbig3 css added')
print('2 cols x 3 rows, bars visible')
