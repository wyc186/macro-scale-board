# -*- coding: utf-8 -*-
import sys, json, re
sys.stdout.reconfigure(encoding='utf-8')
from pathlib import Path
js = Path('_interactive.js'); t = js.read_text(encoding='utf-8')
# 1) swap colors: D=+1 (多) -> red, D=-1 (空) -> green
t = t.replace("if (D === 1) col = 'rgba(31,122,77,' + (0.15 + 0.8 * st).toFixed(2) + ')';",
              "if (D === 1) col = 'rgba(180,81,60,' + (0.15 + 0.8 * st).toFixed(2) + ')';", 1)
t = t.replace("else if (D === -1) col = 'rgba(180,81,60,' + (0.15 + 0.8 * st).toFixed(2) + ')';",
              "else if (D === -1) col = 'rgba(31,122,77,' + (0.15 + 0.8 * st).toFixed(2) + ')';", 1)
# 2) legend text + swatches -> red = 多, green = 空
t = t.replace("<span class=\\\"ovhlg\\\"><i style=\\\"background:rgba(180,81,60,.9)\\\"></i>空（红）</span>", "X1")
# (handled via regex below since quoting varies)
t = t.replace('>空（红）</span>', '>多（红）</span>')
t = t.replace('>多（绿）</span>', '>空（绿）</span>')
t = t.replace('<i style="background:rgba(180,81,60,.9)"></i>多（红）', '<i style="background:rgba(180,81,60,.9)"></i>多（红）')
# 3) remove my IC caveat note
t = t.replace('<br><span style="color:#b4513c">注意：这是模型方向（历史近似回算，12M IC≈0，历史上红色日后反而略偏涨）</span>', '')
t = t.replace('共振方向热力图 · ', '多空热力图（红=多 · 绿=空）· ', 1)
js.write_text(t, encoding='utf-8')
print('legend markers:', t.count('多（红）'), t.count('空（绿）'), '| caveat removed:', 'IC≈0' not in t)
h = Path('../outputs/kb.html').read_text(encoding='utf-8')
s0 = h.index('<script>') + len('<script>'); s1 = h.index('</script>', s0)
S = h[s0:s1]
iC = S.index('window.__OVHIST__ = ') + len('window.__OVHIST__ = ')
dec = json.JSONDecoder(); _, idx = dec.raw_decode(S[iC:])
S2 = S[:iC+idx] + ';\n' + Path('_interactive.js').read_text(encoding='utf-8')
h = h[:s0] + S2 + h[s1:]
Path('../outputs/kb.html').write_text(h, encoding='utf-8')
print('synced')
