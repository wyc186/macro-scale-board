# -*- coding: utf-8 -*-
import sys
sys.stdout.reconfigure(encoding='utf-8')
from pathlib import Path
css = ('/* ovmainbig2 */'
       '.ovhead{font-size:15px !important;height:auto !important}'
       '.ovhead .ovr b{font-size:22px !important}'
       '.ovnote{font-size:13px !important}'
       '.ovrow{gap:44px !important;height:auto !important;min-height:240px;margin:18px 0 10px !important}'
       '.ovcol{flex:0 0 360px !important;max-width:360px !important;height:auto !important;overflow:visible !important;gap:6px !important}'
       '.ovcap{font-size:15px !important}'
       '.ovchip{font-size:15px !important;padding:4px 13px !important;border-radius:14px !important}'
       '.ovgwrap{width:760px !important}'
       '.ovgcap{font-size:17px !important}'
       '.ovgbar{height:26px !important;border-radius:13px !important;margin:28px 0 24px !important}'
       '.ovgdot{width:32px !important;height:32px !important;top:-3px !important}'
       '.ovgthr{top:-8px !important;bottom:-8px !important;width:4px !important}'
       '.ovgticks{font-size:15px !important;height:22px !important}'
       '.ovghint{font-size:14px !important}')
h = Path('../outputs/kb.html').read_text(encoding='utf-8')
if 'ovmainbig2' not in h:
    h = h.replace('</style>', css + '\n</style>', 1)
    Path('../outputs/kb.html').write_text(h, encoding='utf-8')
p = Path('refresh_board.py'); r = p.read_text(encoding='utf-8')
if 'ovmainbig2' not in r:
    anchor = "    if 'ovnofit' not in html:"
    ins = ("    if 'ovmainbig2' not in html:\n"
           "        html = html.replace('</style>', " + repr(css) + " + '\\n</style>')\n")
    if anchor in r:
        r = r.replace(anchor, ins + anchor, 1); p.write_text(r, encoding='utf-8'); print('refresh mainbig2 css added')
print('main gauge enlarged')
