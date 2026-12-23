# -*- coding: utf-8 -*-
import sys
sys.stdout.reconfigure(encoding='utf-8')
from pathlib import Path
css = ('/* ovfix2 */'
       '#ovthumbsvg,#ovthumbsvg2{height:118px !important}'
       '.ovrow{height:118px !important}'
       '.ovcol{height:108px !important}')
h = Path('../outputs/kb.html').read_text(encoding='utf-8')
if 'ovfix2' not in h:
    h = h.replace('</style>', css + '\n</style>', 1)
    Path('../outputs/kb.html').write_text(h, encoding='utf-8')
p = Path('refresh_board.py'); r = p.read_text(encoding='utf-8')
if 'ovfix2' not in r:
    anchor = "    if 'ovthumbbig2' not in html:"
    ins = ("    if 'ovfix2' not in html:\n"
           "        html = html.replace('</style>', " + repr(css) + " + '\\n</style>')\n")
    if anchor in r:
        r = r.replace(anchor, ins + anchor, 1)
        p.write_text(r, encoding='utf-8'); print('refresh fix2 css added')
print('chips + thumbs balanced')
