# -*- coding: utf-8 -*-
import sys
sys.stdout.reconfigure(encoding='utf-8')
from pathlib import Path
css = ('/* ovmainbig */'
       '.ovhsvg{height:150px !important}')
h = Path('../outputs/kb.html').read_text(encoding='utf-8')
if 'ovmainbig' not in h:
    h = h.replace('</style>', css + '\n</style>', 1)
    Path('../outputs/kb.html').write_text(h, encoding='utf-8')
p = Path('refresh_board.py'); r = p.read_text(encoding='utf-8')
if 'ovmainbig' not in r:
    anchor = "    if 'ovfinal' not in html:"
    ins = ("    if 'ovmainbig' not in html:\n"
           "        html = html.replace('</style>', " + repr(css) + " + '\\n</style>')\n")
    if anchor in r:
        r = r.replace(anchor, ins + anchor, 1)
        p.write_text(r, encoding='utf-8'); print('refresh mainbig css added')
print('main curves restored to 150px')
