# -*- coding: utf-8 -*-
import sys, json
sys.stdout.reconfigure(encoding='utf-8')
from pathlib import Path
js = Path('_interactive.js'); t = js.read_text(encoding='utf-8')
old = """      const lab = svg.querySelector('.ovhval');
      if (lab){
        lab.setAttribute('x', Math.max(4, Math.min(X + 6, W - R - 74)));
        lab.setAttribute('y', Math.max(Y - 8, T + 12));
        lab.textContent = H.d[i] + '  ' + fmt(H[cc.k][i]);
      }"""
new = """      const lab = svg.querySelector('.ovhval');
      if (lab){
        var _left = (X > W - R - 140);
        lab.setAttribute('x', _left ? (X - 6) : (X + 6));
        lab.setAttribute('text-anchor', _left ? 'end' : 'start');
        lab.setAttribute('y', (Y < T + 26) ? (Y + 16) : (Y - 8));
        lab.textContent = H.d[i] + '  ' + fmt(H[cc.k][i]);
      }"""
if old in t:
    t = t.replace(old, new, 1); js.write_text(t, encoding='utf-8'); print('label placement improved')
else:
    print('anchor missing')
h = Path('../outputs/kb.html').read_text(encoding='utf-8')
s0 = h.index('<script>') + len('<script>'); s1 = h.index('</script>', s0)
S = h[s0:s1]
iC = S.index('window.__OVHIST__ = ') + len('window.__OVHIST__ = ')
dec = json.JSONDecoder(); _, idx = dec.raw_decode(S[iC:])
S2 = S[:iC+idx] + ';\n' + Path('_interactive.js').read_text(encoding='utf-8')
h = h[:s0] + S2 + h[s1:]
Path('../outputs/kb.html').write_text(h, encoding='utf-8')
print('synced')
