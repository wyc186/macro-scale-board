# -*- coding: utf-8 -*-
import sys
sys.stdout.reconfigure(encoding='utf-8')
from pathlib import Path
css = ('/* ovfixheight */'
       '.ovhead{flex-wrap:nowrap;overflow:hidden;height:30px;align-items:center}'
       '.ovrow{height:252px;align-items:center}'
       '.ovcol{height:236px;overflow:hidden}'
       '#ovsum{height:1.8em;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}'
       '.ovgcap{white-space:nowrap;overflow:hidden}'
       '#ovhread{white-space:nowrap;overflow:hidden;text-overflow:ellipsis}'
       '.ovwrap .ovhead .ovr{white-space:nowrap}')
h = Path('../outputs/kb.html').read_text(encoding='utf-8')
if 'ovfixheight' not in h:
    h = h.replace('</style>', css + '\n</style>', 1)
    Path('../outputs/kb.html').write_text(h, encoding='utf-8')
p = Path('refresh_board.py'); r = p.read_text(encoding='utf-8')
if 'ovfixheight' not in r:
    anchor = "    if '.ovgdot{animation:ovbreath' not in html:"
    ins = ("    if 'ovfixheight' not in html:\n"
           "        html = html.replace('</style>', " + repr(css) + " + '\\n</style>')\n")
    if anchor in r:
        r = r.replace(anchor, ins + anchor, 1)
        p.write_text(r, encoding='utf-8'); print('refresh height css added')
print('heights fixed')
