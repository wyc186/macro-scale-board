# -*- coding: utf-8 -*-
import sys
sys.stdout.reconfigure(encoding='utf-8')
from pathlib import Path
sp = ('/* ovspacing */'
      '.ovhead{margin-bottom:20px}'
      '.ovrow{margin:24px 0 16px}'
      '.ovread{margin:12px 0 0}'
      '#ovhist{margin-top:38px;padding-top:20px;border-top:1px solid #e6e9ec}'
      '#ovhcharts{margin-top:10px}'
      '.ovhbox{margin:26px 0 34px}'
      '.ovhsvg{height:230px}'
      '.ovhctl{margin:20px 0 10px}'
      '#ovbal6{margin-top:40px;padding-top:20px;border-top:1px solid #e6e9ec}'
      '.ovbrow{margin:9px 0}'
      '.ovgwrap{margin:6px 0}'
      '.ovbody{padding:0 6px}')
h = Path('../outputs/kb.html').read_text(encoding='utf-8')
if 'ovspacing' not in h:
    h = h.replace('</style>', sp + '\n</style>', 1)
    Path('../outputs/kb.html').write_text(h, encoding='utf-8')
p = Path('refresh_board.py'); r = p.read_text(encoding='utf-8')
if 'ovspacing' not in r:
    anchor = '    if \'ovbig-ovwrap\' not in html:'
    ins = ("    if 'ovspacing' not in html:\n"
           "        html = html.replace('</style>', " + repr(sp) + " + '\\n</style>')\n")
    if anchor in r:
        r = r.replace(anchor, ins + anchor, 1)
        p.write_text(r, encoding='utf-8'); print('refresh spacing css added')
    else:
        print('anchor missing')
print('spacing added')
