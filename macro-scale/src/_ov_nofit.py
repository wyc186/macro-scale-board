import sys
sys.stdout.reconfigure(encoding='utf-8')
from pathlib import Path
css = ('/* ovnofit */'
       '#ovsum{display:block !important;height:auto !important;white-space:normal !important;overflow:visible !important}'
       '.ovchip{font-size:12px !important;padding:2px 9px !important}'
       '.ovrow{height:auto !important;min-height:120px}')
h = Path('../outputs/kb.html').read_text(encoding='utf-8')
if 'ovnofit' not in h:
    h = h.replace('</style>', css + '\n</style>', 1)
    Path('../outputs/kb.html').write_text(h, encoding='utf-8')
p = Path('refresh_board.py'); r = p.read_text(encoding='utf-8')
if 'ovnofit' not in r:
    anchor = "    if 'ovheat' not in html:"
    ins = ("    if 'ovnofit' not in html:\n"
           "        html = html.replace('</style>', " + repr(css) + " + '\\n</style>')\n")
    if anchor in r:
        r = r.replace(anchor, ins + anchor, 1); p.write_text(r, encoding='utf-8')
print('no-fit relaxations')
