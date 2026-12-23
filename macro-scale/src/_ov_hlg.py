# -*- coding: utf-8 -*-
import sys, json
sys.stdout.reconfigure(encoding='utf-8')
from pathlib import Path
js = Path('_interactive.js'); t = js.read_text(encoding='utf-8')
old_head = "    var html = '<div class=\"ovheat-head\">共振方向热力图（红=空 · 绿=多，深浅=力度 |2R−1|）· 点任意一天 → 上方全部联动</div><div class=\"ovheat-grid\">';"
new_head = ("    var html = '<div class=\"ovheat-head\">共振方向热力图 · <span class=\"ovhlg\"><i style=\"background:rgba(180,81,60,.9)\"></i>空（红）</span>' +\n"
            "      '<span class=\"ovhlg\"><i style=\"background:#eef1f3\"></i>中性</span>' +\n"
            "      '<span class=\"ovhlg\"><i style=\"background:rgba(31,122,77,.9)\"></i>多（绿）</span>' +\n"
            "      ' · 深浅=力度 |2R−1| · 点任意一天 → 上方全部联动</div><div class=\"ovheat-grid\">';")
if old_head not in t:
    print('head anchor missing')
else:
    t = t.replace(old_head, new_head, 1)
old_title = "'\" title=\"' + c[2] + '  R ' + ((R === null || R === undefined) ? '—' : (+R).toFixed(2)) + '\" style=\"background:' + col + '\"></span>'"
new_title = "'\" title=\"' + c[2] + '  R ' + ((R === null || R === undefined) ? '—' : (+R).toFixed(2)) + ' 方向' + (D === -1 ? '空' : (D === 1 ? '多' : '中性')) + '\" style=\"background:' + col + '\"></span>'"
if old_title in t:
    t = t.replace(old_title, new_title, 1); print('tooltip updated')
else:
    print('title anchor missing')
js.write_text(t, encoding='utf-8')
css = ('/* ovhlg */'
       '.ovhlg{display:inline-flex;align-items:center;gap:4px;margin-right:10px;font-size:12px;color:#3d4852}'
       '.ovhlg i{display:inline-block;width:12px;height:12px;border-radius:2px}')
h = Path('../outputs/kb.html').read_text(encoding='utf-8')
if 'ovhlg' not in h:
    h = h.replace('</style>', css + '\n</style>', 1)
s0 = h.index('<script>') + len('<script>'); s1 = h.index('</script>', s0)
S = h[s0:s1]
iC = S.index('window.__OVHIST__ = ') + len('window.__OVHIST__ = ')
dec = json.JSONDecoder(); _, idx = dec.raw_decode(S[iC:])
S2 = S[:iC+idx] + ';\n' + Path('_interactive.js').read_text(encoding='utf-8')
h = h[:s0] + S2 + h[s1:]
Path('../outputs/kb.html').write_text(h, encoding='utf-8')
p = Path('refresh_board.py'); r = p.read_text(encoding='utf-8')
if 'ovhlg' not in r:
    anchor = "    if 'ovgwide' not in html:"
    ins = ("    if 'ovhlg' not in html:\n"
           "        html = html.replace('</style>', " + repr(css) + " + '\\n</style>')\n")
    if anchor in r:
        r = r.replace(anchor, ins + anchor, 1); p.write_text(r, encoding='utf-8'); print('refresh hlg css added')
print('legend added')
