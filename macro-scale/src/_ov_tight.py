# -*- coding: utf-8 -*-
import sys
sys.stdout.reconfigure(encoding='utf-8')
from pathlib import Path
css = ('/* ovtight */'
       '.ovrow{height:110px !important}'
       '.ovcol{height:98px !important}'
       '.ovbrow{margin:1px 0 !important}'
       '.ovchip{font-size:10px !important;padding:1px 5px !important}')
h = Path('../outputs/kb.html').read_text(encoding='utf-8')
if 'ovtight' not in h:
    h = h.replace('</style>', css + '\n</style>', 1)
    Path('../outputs/kb.html').write_text(h, encoding='utf-8')
p = Path('refresh_board.py'); r = p.read_text(encoding='utf-8')
if 'ovtight' not in r:
    anchor = "    if 'ovthumbbig' not in html:"
    ins = ("    if 'ovtight' not in html:\n"
           "        html = html.replace('</style>', " + repr(css) + " + '\\n</style>')\n")
    if anchor in r:
        r = r.replace(anchor, ins + anchor, 1)
        p.write_text(r, encoding='utf-8'); print('refresh tight css added')
print('tightened')
