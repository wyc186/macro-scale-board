# -*- coding: utf-8 -*-
import sys, json
sys.stdout.reconfigure(encoding='utf-8')
from pathlib import Path
# 1) markup
p = Path('board_blocks.py'); s = p.read_text(encoding='utf-8')
old = "'<div id=\"ovbal6\"></div></div></div>')"
new = "'<div id=\"ovbal6\"></div></div>'\n            '<div id=\"ovheat\"></div></div>')"
if old not in s:
    print('markup anchor missing')
else:
    s = s.replace(old, new, 1); p.write_text(s, encoding='utf-8')
# 2) JS
js = Path('_interactive.js'); t = js.read_text(encoding='utf-8')
heat = r'''
  var heat = document.getElementById('ovheat');
  function markHeat(i){
    if (!heat) return;
    var prev = heat.querySelector('.ovhc.on'); if (prev) prev.classList.remove('on');
    var cel = heat.querySelector('.ovhc[data-i="' + i + '"]'); if (cel) cel.classList.add('on');
  }
  function buildHeat(){
    if (!heat || !H.R) return;
    var byY = {}, ys = [];
    for (var i = 0; i < n; i++){
      var ds = H.d[i], y = ds.slice(0, 4);
      var doy = Math.floor((new Date(ds + 'T00:00:00') - new Date(y + '-01-01T00:00:00')) / 86400000) + 1;
      var wk = Math.floor((doy - 1) / 7);
      if (!byY[y]){ byY[y] = []; ys.push(y); }
      byY[y].push([i, wk, ds]);
    }
    var html = '<div class="ovheat-head">共振方向热力图（红=空 · 绿=多，深浅=力度 |2R−1|）· 点任意一天 → 上方全部联动</div><div class="ovheat-grid">';
    ys.forEach(function(y){
      html += '<div class="ovheat-row"><span class="ovheat-y">' + y + '</span>';
      var cells = [];
      byY[y].forEach(function(c){ cells[c[1]] = c; });
      for (var w = 0; w < 53; w++){
        var c = cells[w];
        if (!c){ html += '<span class="ovhc empty"></span>'; continue; }
        var k = c[0], R = H.R[k], D = H.D ? H.D[k] : 0;
        var st = (R === null || R === undefined || !isFinite(R)) ? 0 : Math.abs(2 * R - 1);
        var col = '#eef1f3';
        if (D === 1) col = 'rgba(31,122,77,' + (0.15 + 0.8 * st).toFixed(2) + ')';
        else if (D === -1) col = 'rgba(180,81,60,' + (0.15 + 0.8 * st).toFixed(2) + ')';
        html += '<span class="ovhc" data-i="' + k + '" title="' + c[2] + '  R ' + ((R === null || R === undefined) ? '—' : (+R).toFixed(2)) + '" style="background:' + col + '"></span>';
      }
      html += '</div>';
    });
    heat.innerHTML = html + '</div>';
    heat.onclick = function(ev){
      var cel = ev.target.closest ? ev.target.closest('.ovhc[data-i]') : null;
      if (!cel) return;
      var v = +cel.getAttribute('data-i');
      slider.value = v;
      setIdx(v);
      if (typeof up6 === 'function') up6(v);
      if (typeof upAll === 'function') upAll(v);
      drawThumb(v);
      markHeat(v);
    };
    markHeat(+slider.value);
  }
'''
if 'function buildHeat' not in t:
    anchor = "  var _raf = null;"
    if anchor not in t:
        print('js anchor missing')
    else:
        t = t.replace(anchor, heat + "\n" + anchor, 1)
    # markHeat on slide
    t = t.replace("      drawThumb(v);\n    });", "      drawThumb(v);\n      if (typeof markHeat === 'function') markHeat(v);\n    });", 1)
    t = t.replace("  drawThumb(_i0);\n}", "  drawThumb(_i0);\n  if (typeof buildHeat === 'function') buildHeat();\n}", 1)
    js.write_text(t, encoding='utf-8')
    print('heatmap JS added')
# 3) CSS
css = ('/* ovheat */'
       '#ovheat{margin-top:18px;padding-top:14px;border-top:1px solid #e6e9ec}'
       '.ovheat-head{font-size:12px;color:#6b7480;margin-bottom:6px}'
       '.ovheat-grid{display:flex;flex-direction:column;gap:2px}'
       '.ovheat-row{display:flex;align-items:center;gap:2px}'
       '.ovheat-y{width:36px;font-size:10.5px;color:#8c959f;flex:0 0 36px}'
       '.ovhc{width:17px;height:15px;border-radius:2px;background:#eef1f3;display:inline-block;cursor:pointer}'
       '.ovhc.empty{background:transparent;cursor:default}'
       '.ovhc:hover{outline:1px solid #9aa4ae}'
       '.ovhc.on{outline:2px solid #1f3c48;outline-offset:1px}')
h = Path('../outputs/kb.html').read_text(encoding='utf-8')
if 'ovheat' not in h:
    h = h.replace('</style>', css + '\n</style>', 1)
s0 = h.index('<script>') + len('<script>'); s1 = h.index('</script>', s0)
S = h[s0:s1]
iC = S.index('window.__OVHIST__ = ') + len('window.__OVHIST__ = ')
dec = json.JSONDecoder(); _, idx = dec.raw_decode(S[iC:])
S2 = S[:iC+idx] + ';\n' + Path('_interactive.js').read_text(encoding='utf-8')
h = h[:s0] + S2 + h[s1:]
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
p2 = Path('refresh_board.py'); r = p2.read_text(encoding='utf-8')
if 'ovheat' not in r:
    anchor = "    if 'ovchartsbig' not in html:"
    ins = ("    if 'ovheat' not in html:\n"
           "        html = html.replace('</style>', " + repr(css) + " + '\\n</style>')\n")
    if anchor in r:
        r = r.replace(anchor, ins + anchor, 1); p2.write_text(r, encoding='utf-8'); print('refresh heat css added')
print('heatmap markup/css/js done')
