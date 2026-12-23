import sys
sys.stdout.reconfigure(encoding='utf-8')
from pathlib import Path
p = Path('board_blocks.py'); s = p.read_text(encoding='utf-8')
s = s.replace('    tiles = []\n    if "T1" in by:', '    tiles = {}   # T号 → 保证按 T1..T6 排序\n    if "T1" in by:')
for k in ["T1","T2","T3","T4","T5","T6"]:
    s = s.replace('tiles.append(_t("%s",' % k, 'tiles["%s"] = _t("%s",' % (k, k))
s = s.replace('return head + \'<div class="ovgrid">\' + "".join(tiles) + "</div>"',
              'return head + \'<div class="ovgrid">\' + "".join(tiles[k] for k in sorted(tiles)) + "</div>"')
s = s.replace('    body = "".join("<tr><td><b>%s</b></td><td>%s</td><td>%s</td><td>%s</td></tr>" % r for r in rows)',
              '    rows = sorted(rows, key=lambda r: r[0])\n    body = "".join("<tr><td><b>%s</b></td><td>%s</td><td>%s</td><td>%s</td></tr>" % r for r in rows)')
p.write_text(s, encoding='utf-8')
print('tiles keyed:', s.count('tiles["T'), '| sorted(tiles):', 'sorted(tiles)' in s, '| findings sorted:', 'rows = sorted(rows' in s)
