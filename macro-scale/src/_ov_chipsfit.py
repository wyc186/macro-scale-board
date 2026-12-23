# -*- coding: utf-8 -*-
import sys
sys.stdout.reconfigure(encoding='utf-8')
from pathlib import Path
css = ('/* ovchipsfit */'
       '.ovrow{height:128px}'
       '.ovcol{height:118px}'
       '.ovchip{font-size:11px;padding:1px 7px;line-height:1.3;border-radius:9px}')
h = Path('../outputs/kb.html').read_text(encoding='utf-8')
if 'ovchipsfit' not in h:
    h = h.replace('</style>', css + '\n</style>', 1)
    Path('../outputs/kb.html').write_text(h, encoding='utf-8')
p = Path('refresh_board.py'); r = p.read_text(encoding='utf-8')
if 'ovchipsfit' not in r:
    anchor = "    if 'ovbalbig3' not in html:"
    ins = ("    if 'ovchipsfit' not in html:\n"
           "        html = html.replace('</style>', " + repr(css) + " + '\\n</style>')\n")
    if anchor in r:
        r = r.replace(anchor, ins + anchor, 1)
        p.write_text(r, encoding='utf-8'); print('refresh chipsfit css added')
print('chips fit')
