# -*- coding: utf-8 -*-
import sys, json
sys.stdout.reconfigure(encoding='utf-8')
from pathlib import Path
js = Path('_interactive.js'); t = js.read_text(encoding='utf-8')
# main charts: label under dashed line
old = """      const lab = svg.querySelector('.ovhval');
      if (lab){
        var _left = (X > W - R - 140);
        lab.setAttribute('x', _left ? (X - 6) : (X + 6));
        lab.setAttribute('text-anchor', _left ? 'end' : 'start');
        lab.setAttribute('y', (Y < T + 26) ? (Y + 16) : (Y - 8));
        lab.textContent = H.d[i] + '  ' + fmt(H[cc.k][i]);
      }"""
new = """      const lab = svg.querySelector('.ovhval');
      if (lab){
        lab.setAttribute('x', Math.max(64, Math.min(X, W - R - 64)));
        lab.setAttribute('text-anchor', 'middle');
        lab.setAttribute('y', HH - 4);
        lab.textContent = H.d[i] + ' · ' + fmt(H[cc.k][i]);
      }"""
if old in t:
    t = t.replace(old, new, 1); print('main labels moved under line')
else:
    print('main label anchor missing')
# thumbnails: label under dashed line
oldc = "'<text x=\"' + (xi > W - 220 ? xi - 8 : xi + 8) + '\" y=\"' + Math.max(yi - 8, 16) + '\" fill=\"#1f3c48\" font-size=\"15\" font-weight=\"600\" text-anchor=\"' + (xi > W - 220 ? 'end' : 'start') + '\">' + H.d[i] + '  ' + Math.round(H[tb.key][i]).toLocaleString('en-US') + '</text>' +"
newc = "'<text x=\"' + Math.max(80, Math.min(xi, W - R - 80)) + '\" y=\"' + (HH - 3) + '\" fill=\"#1f3c48\" font-size=\"14\" font-weight=\"600\" text-anchor=\"middle\">' + H.d[i] + ' · ' + Math.round(H[tb.key][i]).toLocaleString('en-US') + '</text>' +"
if oldc in t:
    t = t.replace(oldc, newc, 1); print('thumb labels moved under line')
else:
    print('thumb label anchor missing')
js.write_text(t, encoding='utf-8')
h = Path('../outputs/kb.html').read_text(encoding='utf-8')
s0 = h.index('<script>') + len('<script>'); s1 = h.index('</script>', s0)
S = h[s0:s1]
iC = S.index('window.__OVHIST__ = ') + len('window.__OVHIST__ = ')
dec = json.JSONDecoder(); _, idx = dec.raw_decode(S[iC:])
S2 = S[:iC+idx] + ';\n' + Path('_interactive.js').read_text(encoding='utf-8')
h = h[:s0] + S2 + h[s1:]
Path('../outputs/kb.html').write_text(h, encoding='utf-8')
print('synced')
