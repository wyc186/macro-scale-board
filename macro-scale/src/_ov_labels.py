# -*- coding: utf-8 -*-
import sys, json
sys.stdout.reconfigure(encoding='utf-8')
from pathlib import Path
js = Path('_interactive.js'); t = js.read_text(encoding='utf-8')
# A. main svg: add value label element
a = "'<circle class=\"ovhp\" cx=\"-10\" cy=\"-10\" r=\"4\" fill=\"' + cc.c + '\" stroke=\"#fff\" stroke-width=\"1.5\"/>' +"
if a in t:
    t = t.replace(a, a + "\n      '<text class=\"ovhval\" x=\"0\" y=\"0\" fill=\"#1f3c48\" font-size=\"13\" font-weight=\"600\"></text>' +", 1)
    print('main label element added')
else:
    print('A anchor missing')
# B. setIdx update label
b = "      const dt = svg.querySelector('.ovhp'); dt.setAttribute('cx', X); dt.setAttribute('cy', Y);\n    });\n    read.textContent = H.d[i] + '  上证 ' + fmt(H.sh[i]) + '  ｜  标普 ' + fmt(H.spx[i]);"
if b in t:
    nb = ("      const dt = svg.querySelector('.ovhp'); dt.setAttribute('cx', X); dt.setAttribute('cy', Y);\n"
          "      const lab = svg.querySelector('.ovhval');\n"
          "      if (lab){\n"
          "        lab.setAttribute('x', Math.max(4, Math.min(X + 6, W - R - 74)));\n"
          "        lab.setAttribute('y', Math.max(Y - 8, T + 12));\n"
          "        lab.textContent = H.d[i] + '  ' + fmt(H[cc.k][i]);\n"
          "      }\n"
          "    });\n"
          "    var _dd = Math.round((new Date(H.d[n-1]) - new Date(H.d[i])) / 86400000);\n"
          "    var _rel = (i === n-1) ? '（最新）' : ('（' + _dd + ' 天前）');\n"
          "    read.textContent = H.d[i] + _rel + '  上证 ' + fmt(H.sh[i]) + '  ｜  标普 ' + fmt(H.spx[i]);")
    t = t.replace(b, nb, 1); print('setIdx labels + relative time added')
else:
    print('B anchor missing')
# C. thumbnails label
c = """        '<text x="' + L + '" y="' + (HH - 3) + '" fill="#9aa4ae" font-size="13">' + H.d[a] + '</text>' +"""
if c in t:
    add = ("        '<text x=\"' + (xi > W - 220 ? xi - 8 : xi + 8) + '\" y=\"' + Math.max(yi - 8, 16) + '\" fill=\"#1f3c48\" font-size=\"15\" font-weight=\"600\" text-anchor=\"' + (xi > W - 220 ? 'end' : 'start') + '\">' + H.d[i] + '  ' + Math.round(H[tb.key][i]).toLocaleString('en-US') + '</text>' +\n")
    t = t.replace(c, add + c, 1); print('thumbnail label added')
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
