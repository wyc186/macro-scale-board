# -*- coding: utf-8 -*-
import sys, json
sys.stdout.reconfigure(encoding='utf-8')
from pathlib import Path
# 1) board_blocks markup: bottom row with thumbnail + six balances
p = Path('board_blocks.py'); s = p.read_text(encoding='utf-8')
old = "'<span id=\"ovhread\"></span></div>'\n            '<div id=\"ovbal6\"></div></div>')"
new = ("'<span id=\"ovhread\"></span></div>'\n"
       "            '<div id=\"ovbottom\"><div id=\"ovthumbwrap\"><div class=\"ovhcap\">上证 · 当时区间缩略（滑块日期 ±约 250 个交易日）</div>'\n"
       "            '<svg id=\"ovthumbsvg\" preserveAspectRatio=\"none\"></svg></div>'\n"
       "            '<div id=\"ovbal6\"></div></div></div>')")
if old not in s:
    print('board_blocks hist anchor missing')
else:
    s = s.replace(old, new, 1); p.write_text(s, encoding='utf-8')
# 2) JS: thumbnail draw + hooks
js = Path('_interactive.js'); t = js.read_text(encoding='utf-8')
draw = r'''
  var thumb = document.getElementById('ovthumbsvg');
  function drawThumb(i){
    if (!thumb) return;
    var half = 250, a = Math.max(0, i - half), b = Math.min(n - 1, i + half);
    if (b - a < 5){ a = Math.max(0, b - 20); }
    var W = 620, HH = 140, L = 8, R = 58, T = 10, B = 16;
    var vals = H.sh.slice(a, b + 1);
    var mn = Math.min.apply(null, vals), mx = Math.max.apply(null, vals);
    if (mx - mn < 1e-6) mx = mn + 1;
    var X = function(j){ return L + (j / Math.max(1, (b - a))) * (W - L - R); };
    var Y = function(v){ return T + (1 - (v - mn) / (mx - mn)) * (HH - T - B); };
    var d = vals.map(function(v, j){ return (j ? 'L' : 'M') + X(j).toFixed(1) + ' ' + Y(v).toFixed(1); }).join(' ');
    var xi = X(i - a), yi = Y(H.sh[i]);
    thumb.setAttribute('viewBox', '0 0 ' + W + ' ' + HH);
    thumb.innerHTML =
      '<path d="' + d + '" fill="none" stroke="#1f4e5f" stroke-width="1.4"/>' +
      '<line x1="' + xi + '" y1="' + T + '" x2="' + xi + '" y2="' + (HH - B) + '" stroke="#b4513c" stroke-width="1" stroke-dasharray="3 3"/>' +
      '<circle cx="' + xi + '" cy="' + yi + '" r="4" fill="#1f4e5f" stroke="#fff" stroke-width="1.5"/>' +
      '<text x="' + (W - R + 6) + '" y="' + (Y(mx) + 3) + '" fill="#9aa4ae" font-size="12">' + Math.round(mx).toLocaleString('en-US') + '</text>' +
      '<text x="' + (W - R + 6) + '" y="' + (Y(mn) + 3) + '" fill="#9aa4ae" font-size="12">' + Math.round(mn).toLocaleString('en-US') + '</text>' +
      '<text x="' + L + '" y="' + (HH - 3) + '" fill="#9aa4ae" font-size="11">' + H.d[a] + '</text>' +
      '<text x="' + (W - R) + '" y="' + (HH - 3) + '" fill="#9aa4ae" font-size="11" text-anchor="end">' + H.d[b] + '</text>';
  }
'''
if 'function drawThumb' not in t:
    anchor = "  var _raf = null;"
    if anchor not in t:
        print('JS raf anchor missing')
    else:
        t = t.replace(anchor, draw + "\n" + anchor, 1)
    t = t.replace("      if (typeof upAll === 'function') upAll(v);\n    });",
                  "      if (typeof upAll === 'function') upAll(v);\n      drawThumb(v);\n    });", 1)
    t = t.replace("  if (typeof upAll === 'function') upAll(n - 1);\n}",
                  "  if (typeof upAll === 'function') upAll(n - 1);\n  drawThumb(n - 1);\n}", 1)
    js.write_text(t, encoding='utf-8')
    print('drawThumb installed')
# 3) CSS
css = ('/* ovthumb */'
       '.ovhsvg{height:140px}'
       '.ovrow{height:168px}'
       '.ovcol{height:152px}'
       '#ovbottom{display:flex;gap:28px;align-items:flex-start;margin-top:14px;padding-top:12px;border-top:1px solid #e6e9ec}'
       '#ovthumbwrap{flex:0 0 46%;min-width:0}'
       '#ovthumbsvg{width:100%;height:140px;display:block}'
       '#ovbal6{flex:1 1 0;display:grid;grid-template-columns:1fr 1fr;column-gap:22px;margin-top:0;padding-top:0;border-top:none}'
       '.ovbname{width:108px;font-size:13px}'
       '.ovbval{width:56px;font-size:13px}')
h = Path('../outputs/kb.html').read_text(encoding='utf-8')
if 'ovthumb' not in h:
    h = h.replace('</style>', css + '\n</style>', 1)
# sync script
s0 = h.index('<script>') + len('<script>'); s1 = h.index('</script>', s0)
S = h[s0:s1]
iC = S.index('window.__OVHIST__ = ') + len('window.__OVHIST__ = ')
dec = json.JSONDecoder(); _, idx = dec.raw_decode(S[iC:])
S2 = S[:iC+idx] + ';\n' + Path('_interactive.js').read_text(encoding='utf-8')
h = h[:s0] + S2 + h[s1:]
# regenerate overview markup
sys.path.insert(0, str(Path('.').resolve()))
import board_blocks as BB
snap = json.load(open(sorted(Path('../outputs').glob('snapshot_*.json'))[-1], encoding='utf-8'))
KP = Path('../outputs/kp')
t5 = json.load(open(KP/'t5.json', encoding='utf-8')); t4 = json.load(open(KP/'t4.json', encoding='utf-8'))
t2 = json.load(open(KP/'t2.json', encoding='utf-8')); fresh = json.load(open(KP/'fresh.json', encoding='utf-8'))
ov = BB.overview(snap, t5, t4, t2, snap.get('global_pricing') or {}, fresh)
i0 = h.index('<div class="ovwrap">'); i1_ = h.index('<div class="freshbar">', i0)
h = h[:i0] + '<div class="ovwrap">' + ov + '</div>\n' + h[i1_:]
Path('../outputs/kb.html').write_text(h, encoding='utf-8')
# refresh_board css
p = Path('refresh_board.py'); r = p.read_text(encoding='utf-8')
if 'ovthumb' not in r:
    anchor = "    if 'ovsubbig' not in html:"
    ins = ("    if 'ovthumb' not in html:\n"
           "        html = html.replace('</style>', " + repr(css) + " + '\\n</style>')\n")
    if anchor in r:
        r = r.replace(anchor, ins + anchor, 1); p.write_text(r, encoding='utf-8'); print('refresh thumb css added')
print('done')
