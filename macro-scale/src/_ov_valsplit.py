# -*- coding: utf-8 -*-
import sys, json
sys.stdout.reconfigure(encoding='utf-8')
from pathlib import Path
js = Path('_interactive.js'); t = js.read_text(encoding='utf-8')
# A. main svg: add date element
a = "'<text class=\"ovhval\" x=\"0\" y=\"0\" fill=\"#1f3c48\" font-size=\"13\" font-weight=\"600\"></text>' +"
if a in t:
    t = t.replace(a, a + "\n      '<text class=\"ovhdate\" x=\"0\" y=\"0\" fill=\"#6b7480\" font-size=\"12\" text-anchor=\"middle\"></text>' +", 1)
    print('date element added')
else:
    print('A anchor missing')
# B. setIdx: value label near dot, date bottom
old = """      const lab = svg.querySelector('.ovhval');
      if (lab){
        lab.setAttribute('x', Math.max(64, Math.min(X, W - R - 64)));
        lab.setAttribute('text-anchor', 'middle');
        lab.setAttribute('y', HH - 4);
        lab.textContent = H.d[i] + ' · ' + fmt(H[cc.k][i]);
      }"""
new = """      const lab = svg.querySelector('.ovhval');
      if (lab){
        var _left = (X > W - R - 80);
        lab.setAttribute('x', _left ? (X - 8) : (X + 8));
        lab.setAttribute('text-anchor', _left ? 'end' : 'start');
        lab.setAttribute('y', (Y < T + 26) ? (Y + 16) : (Y - 6));
        lab.textContent = fmt(H[cc.k][i]);
      }
      const dl = svg.querySelector('.ovhdate');
      if (dl){
        dl.setAttribute('x', Math.max(64, Math.min(X, W - R - 64)));
        dl.setAttribute('y', HH - 4);
        dl.textContent = H.d[i];
      }"""
if old in t:
    t = t.replace(old, new, 1); print('main split labels')
else:
    print('B anchor missing')
# C. thumbnails: value near dot + date only bottom
oldc = "'<text x=\"' + Math.max(80, Math.min(xi, W - R - 80)) + '\" y=\"' + (HH - 3) + '\" fill=\"#1f3c48\" font-size=\"14\" font-weight=\"600\" text-anchor=\"middle\">' + H.d[i] + ' · ' + Math.round(H[tb.key][i]).toLocaleString('en-US') + '</text>' +"
newc = ("'<text x=\"' + Math.max(80, Math.min(xi, W - R - 80)) + '\" y=\"' + (HH - 3) + '\" fill=\"#6b7480\" font-size=\"14\" text-anchor=\"middle\">' + H.d[i] + '</text>' +\n"
        "        '<text x=\"' + (xi > W - 220 ? xi - 10 : xi + 10) + '\" y=\"' + ((yi < T + 30) ? (yi + 18) : (yi - 10)) + '\" fill=\"#1f3c48\" font-size=\"16\" font-weight=\"700\" text-anchor=\"' + (xi > W - 220 ? 'end' : 'start') + '\">' + Math.round(H[tb.key][i]).toLocaleString('en-US') + '</text>' +")
if oldc in t:
    t = t.replace(oldc, newc, 1); print('thumb split labels')
else:
    print('C anchor missing')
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
