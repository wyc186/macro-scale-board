# -*- coding: utf-8 -*-
import sys, json
sys.stdout.reconfigure(encoding='utf-8')
from pathlib import Path
js = Path('_interactive.js'); t = js.read_text(encoding='utf-8')
block = r'''  var thumbs = [
    {el: document.getElementById('ovthumbsvg'), key: 'sh', color: '#1f4e5f'},
    {el: document.getElementById('ovthumbsvg2'), key: 'spx', color: '#8b5e34'}
  ];
  function drawThumb(i){
    thumbs.forEach(function(tb){
      var el = tb.el; if (!el) return;
      var half = 250, a = Math.max(0, i - half), b = Math.min(n - 1, i + half);
      if (b - a < 5){ a = Math.max(0, b - 20); }
      var W = 620, HH = 140, L = 8, R = 58, T = 10, B = 16;
      var vals = H[tb.key].slice(a, b + 1);
      var mn = Math.min.apply(null, vals), mx = Math.max.apply(null, vals);
      if (mx - mn < 1e-6) mx = mn + 1;
      var X = function(j){ return L + (j / Math.max(1, (b - a))) * (W - L - R); };
      var Y = function(v){ return T + (1 - (v - mn) / (mx - mn)) * (HH - T - B); };
      var d = vals.map(function(v, j){ return (j ? 'L' : 'M') + X(j).toFixed(1) + ' ' + Y(v).toFixed(1); }).join(' ');
      var xi = X(i - a), yi = Y(H[tb.key][i]);
      el.setAttribute('viewBox', '0 0 ' + W + ' ' + HH);
      el.innerHTML =
        '<path d="' + d + '" fill="none" stroke="' + tb.color + '" stroke-width="1.4"/>' +
        '<line x1="' + xi + '" y1="' + T + '" x2="' + xi + '" y2="' + (HH - B) + '" stroke="#b4513c" stroke-width="1" stroke-dasharray="3 3"/>' +
        '<circle cx="' + xi + '" cy="' + yi + '" r="4" fill="' + tb.color + '" stroke="#fff" stroke-width="1.5"/>' +
        '<text x="' + (W - R + 6) + '" y="' + (Y(mx) + 3) + '" fill="#9aa4ae" font-size="14">' + Math.round(mx).toLocaleString('en-US') + '</text>' +
        '<text x="' + (W - R + 6) + '" y="' + (Y(mn) + 3) + '" fill="#9aa4ae" font-size="14">' + Math.round(mn).toLocaleString('en-US') + '</text>' +
        '<text x="' + L + '" y="' + (HH - 3) + '" fill="#9aa4ae" font-size="13">' + H.d[a] + '</text>' +
        '<text x="' + (W - R) + '" y="' + (HH - 3) + '" fill="#9aa4ae" font-size="13" text-anchor="end">' + H.d[b] + '</text>';
    });
  }

'''
if 'function drawThumb' not in t:
    anchor = "  var _raf = null;"
    if anchor not in t:
        print('anchor missing')
    else:
        t = t.replace(anchor, block + anchor, 1)
        js.write_text(t, encoding='utf-8'); print('drawThumb restored')
else:
    print('already present')
h = Path('../outputs/kb.html').read_text(encoding='utf-8')
s0 = h.index('<script>') + len('<script>'); s1 = h.index('</script>', s0)
S = h[s0:s1]
iC = S.index('window.__OVHIST__ = ') + len('window.__OVHIST__ = ')
dec = json.JSONDecoder(); _, idx = dec.raw_decode(S[iC:])
S2 = S[:iC+idx] + ';\n' + Path('_interactive.js').read_text(encoding='utf-8')
h = h[:s0] + S2 + h[s1:]
Path('../outputs/kb.html').write_text(h, encoding='utf-8')
print('html js refreshed', 'drawThumb' in h)
