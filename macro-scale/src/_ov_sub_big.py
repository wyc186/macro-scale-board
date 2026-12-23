# -*- coding: utf-8 -*-
import sys
sys.stdout.reconfigure(encoding='utf-8')
from pathlib import Path
css = ('/* ovsubbig */'
       '#ovbal6{column-gap:40px;margin-top:18px;padding-top:14px}'
       '.ovbrow{font-size:14px;gap:12px;margin:8px 0}'
       '.ovbname{width:128px;font-size:14px;color:#1f3c48}'
       '.ovbbar{height:16px;border-radius:8px}'
       '.ovbdot{width:16px;height:16px;top:0;box-shadow:0 0 0 2px #fff}'
       '.ovbval{width:64px;font-size:14px;font-weight:600}'
       '.ovbmid{top:-4px;bottom:-4px}')
h = Path('../outputs/kb.html').read_text(encoding='utf-8')
if 'ovsubbig' not in h:
    h = h.replace('</style>', css + '\n</style>', 1)
    Path('../outputs/kb.html').write_text(h, encoding='utf-8')
p = Path('refresh_board.py'); r = p.read_text(encoding='utf-8')
if 'ovsubbig' not in r:
    anchor = "    if 'ovcompact' not in html:"
    ins = ("    if 'ovsubbig' not in html:\n"
           "        html = html.replace('</style>', " + repr(css) + " + '\\n</style>')\n")
    if anchor in r:
        r = r.replace(anchor, ins + anchor, 1)
        p.write_text(r, encoding='utf-8'); print('refresh subbig css added')
print('sub bars enlarged')
