# -*- coding: utf-8 -*-
import sys
sys.stdout.reconfigure(encoding='utf-8')
from pathlib import Path
css = ('/* ovbalcol */'
       '#ovbal6{display:block;column-gap:0;flex:1 1 0}'
       '.ovbrow{font-size:13.5px;gap:10px;margin:4px 0}'
       '.ovbname{width:122px;font-size:13.5px}'
       '.ovbbar{height:14px}'
       '.ovbdot{width:14px;height:14px;top:0}'
       '.ovbval{width:58px;font-size:13.5px}'
       '#ovthumbsvg,#ovthumbsvg2{height:132px}')
h = Path('../outputs/kb.html').read_text(encoding='utf-8')
if 'ovbalcol' not in h:
    h = h.replace('</style>', css + '\n</style>', 1)
    Path('../outputs/kb.html').write_text(h, encoding='utf-8')
p = Path('refresh_board.py'); r = p.read_text(encoding='utf-8')
if 'ovbalcol' not in r:
    anchor = "    if 'ovthumb2' not in html:"
    ins = ("    if 'ovbalcol' not in html:\n"
           "        html = html.replace('</style>', " + repr(css) + " + '\\n</style>')\n")
    if anchor in r:
        r = r.replace(anchor, ins + anchor, 1)
        p.write_text(r, encoding='utf-8'); print('refresh balcol css added')
print('single-column sub balances')
