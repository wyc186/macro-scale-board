# -*- coding: utf-8 -*-
import sys
sys.stdout.reconfigure(encoding='utf-8')
from pathlib import Path
css = ('/* ovstab2 */'
       '#ovsum{display:block !important;height:1.9em !important;white-space:nowrap !important;overflow:hidden !important;text-overflow:ellipsis !important;line-height:1.6 !important}'
       '.ovhead{height:34px !important;flex-wrap:nowrap !important;overflow:hidden !important}'
       '#ovhist{margin-top:26px !important;padding-top:18px !important}'
       '.ovcol{height:180px !important;overflow:hidden !important}')
h = Path('../outputs/kb.html').read_text(encoding='utf-8')
if 'ovstab2' not in h:
    h = h.replace('</style>', css + '\n</style>', 1)
    Path('../outputs/kb.html').write_text(h, encoding='utf-8')
p = Path('refresh_board.py'); r = p.read_text(encoding='utf-8')
if 'ovstab2' not in r:
    anchor = "    if 'ovcolorswap' not in html:"
    ins = ("    if 'ovstab2' not in html:\n"
           "        html = html.replace('</style>', " + repr(css) + " + '\\n</style>')\n")
    if anchor in r:
        r = r.replace(anchor, ins + anchor, 1); p.write_text(r, encoding='utf-8'); print('refresh stab2 css added')
print('jitter locked and spacing increased')
