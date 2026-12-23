# -*- coding: utf-8 -*-
import sys
sys.stdout.reconfigure(encoding='utf-8')
from pathlib import Path
css = ('/* ovthumbbig2 */'
       '#ovsum{display:none !important}'
       '#ovthumbsvg,#ovthumbsvg2{height:128px !important}'
       '.ovhsvg{height:52px !important}'
       '.ovrow{height:100px !important}'
       '.ovcol{height:90px !important}'
       '#ovhist{margin-top:4px !important;padding-top:4px !important}'
       '.ovhctl{margin:2px 0 0 !important}'
       '#ovbal6{margin-top:5px !important;padding-top:5px !important}')
h = Path('../outputs/kb.html').read_text(encoding='utf-8')
if 'ovthumbbig2' not in h:
    h = h.replace('</style>', css + '\n</style>', 1)
    Path('../outputs/kb.html').write_text(h, encoding='utf-8')
p = Path('refresh_board.py'); r = p.read_text(encoding='utf-8')
if 'ovthumbbig2' not in r:
    anchor = "    if 'ovtight' not in html:"
    ins = ("    if 'ovthumbbig2' not in html:\n"
           "        html = html.replace('</style>', " + repr(css) + " + '\\n</style>')\n")
    if anchor in r:
        r = r.replace(anchor, ins + anchor, 1)
        p.write_text(r, encoding='utf-8'); print('refresh thumbbig2 css added')
print('thumbnails bigger, summary hidden')
