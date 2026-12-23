# -*- coding: utf-8 -*-
import sys, json
sys.stdout.reconfigure(encoding='utf-8')
from pathlib import Path
js = Path('_interactive.js'); t = js.read_text(encoding='utf-8')
a = "'<text x=\"' + L + '\" y=\"' + (HH - 3) + '\" fill=\"#9aa4ae\" font-size=\"13\">' + H.d[a] + '</text>'"
b = "'<text x=\"' + (W - R) + '\" y=\"' + (HH - 3) + '\" fill=\"#9aa4ae\" font-size=\"13\" text-anchor=\"end\">' + H.d[b] + '</text>'"
if a in t:
    t = t.replace(a, "'<text x=\"' + L + '\" y=\"' + (T + 12) + '\" fill=\"#9aa4ae\" font-size=\"13\">' + H.d[a] + '</text>'", 1)
else:
    print('start date anchor missing')
if b in t:
    t = t.replace(b, "'<text x=\"' + (W - R) + '\" y=\"' + (T + 12) + '\" fill=\"#9aa4ae\" font-size=\"13\" text-anchor=\"end\">' + H.d[b] + '</text>'", 1)
else:
    print('end date anchor missing')
js.write_text(t, encoding='utf-8')
h = Path('../outputs/kb.html').read_text(encoding='utf-8')
s0 = h.index('<script>') + len('<script>'); s1 = h.index('</script>', s0)
S = h[s0:s1]
iC = S.index('window.__OVHIST__ = ') + len('window.__OVHIST__ = ')
dec = json.JSONDecoder(); _, idx = dec.raw_decode(S[iC:])
S2 = S[:iC+idx] + ';\n' + Path('_interactive.js').read_text(encoding='utf-8')
h = h[:s0] + S2 + h[s1:]
Path('../outputs/kb.html').write_text(h, encoding='utf-8')
print('start/end dates moved to top corners')
