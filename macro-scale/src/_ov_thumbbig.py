# -*- coding: utf-8 -*-
import sys
sys.stdout.reconfigure(encoding='utf-8')
from pathlib import Path
css = ('/* ovthumbbig */'
       '#ovthumbsvg,#ovthumbsvg2{height:104px !important}'
       '.ovhsvg{height:64px !important}'
       '.ovrow{height:114px !important}'
       '.ovcol{height:102px !important}'
       '.ovchip{font-size:10.5px !important;padding:1px 6px !important;line-height:1.25 !important}'
       '.ovhead{height:22px !important}'
       '#ovhist{margin-top:6px !important;padding-top:4px !important}'
       '.ovhctl{margin:2px 0 0 !important}'
       '#ovbal6{margin-top:6px !important;padding-top:6px !important}'
       '.ovbrow{margin:2px 0 !important}'
       '.ovhcap{font-size:11px !important}'
       '#ovsum{height:1.45em !important;font-size:11.5px !important}')
h = Path('../outputs/kb.html').read_text(encoding='utf-8')
if 'ovthumbbig' not in h:
    h = h.replace('</style>', css + '\n</style>', 1)
    Path('../outputs/kb.html').write_text(h, encoding='utf-8')
p = Path('refresh_board.py'); r = p.read_text(encoding='utf-8')
if 'ovthumbbig' not in r:
    anchor = "    if 'ovchipsfit' not in html:"
    ins = ("    if 'ovthumbbig' not in html:\n"
           "        html = html.replace('</style>', " + repr(css) + " + '\\n</style>')\n")
    if anchor in r:
        r = r.replace(anchor, ins + anchor, 1)
        p.write_text(r, encoding='utf-8'); print('refresh thumbbig css added')
print('thumbnails enlarged')
