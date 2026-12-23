# -*- coding: utf-8 -*-
import sys
sys.stdout.reconfigure(encoding='utf-8')
from pathlib import Path
css = ('/* ovgwide */'
       '.ovrow{flex-wrap:wrap !important;justify-content:center !important;row-gap:10px !important}'
       '.ovgwrap{order:-1;flex:0 0 100% !important;width:auto !important;max-width:1050px !important;margin:0 auto !important}')
h = Path('../outputs/kb.html').read_text(encoding='utf-8')
if 'ovgwide' not in h:
    h = h.replace('</style>', css + '\n</style>', 1)
    Path('../outputs/kb.html').write_text(h, encoding='utf-8')
p = Path('refresh_board.py'); r = p.read_text(encoding='utf-8')
if 'ovgwide' not in r:
    anchor = "    if 'ovmainbig2' not in html:"
    ins = ("    if 'ovgwide' not in html:\n"
           "        html = html.replace('</style>', " + repr(css) + " + '\\n</style>')\n")
    if anchor in r:
        r = r.replace(anchor, ins + anchor, 1); p.write_text(r, encoding='utf-8'); print('refresh gwide css added')
print('gauge made full width')
