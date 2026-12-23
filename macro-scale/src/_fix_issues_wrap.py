# -*- coding: utf-8 -*-
import sys, json, glob
sys.stdout.reconfigure(encoding='utf-8')
from pathlib import Path
import board_blocks as BB
# 1) JS navFilter
js = Path('_interactive.js'); s = js.read_text(encoding='utf-8')
s = s.replace("  const tables = Array.from(document.querySelectorAll('table')).filter(t => !t.closest('.card'));",
              "  const tables = Array.from(document.querySelectorAll('table')).filter(t => !t.closest('.card') && !t.closest('[data-slot=\"ISSUES\"]'));", 1)
s = s.replace("  boxes.forEach(e => {\n    // 四分口面板里的 slot 归 tab 逻辑管",
              "  boxes.forEach(e => {\n    if (key === 'ISSUES' && e.closest('[data-slot=\"ISSUES\"]')) { e.style.display = ''; return; }\n    // 四分口面板里的 slot 归 tab 逻辑管", 1)
js.write_text(s, encoding='utf-8')
# 2) refresh_board: wrap findings+issues in data-slot=ISSUES
p = Path('refresh_board.py'); r = p.read_text(encoding='utf-8')
old = "        html = html[:fi] + BB.findings(snap, t5, t4, t2, gp) + BB.issues(snap, gp, dcheck, t5) + html[di:]"
new = "        html = (html[:fi] + '<div data-slot=\"ISSUES\">' + BB.findings(snap, t5, t4, t2, gp)\n                + BB.issues(snap, gp, dcheck, t5) + '</div>' + html[di:])"
if old not in r:
    print('refresh findings anchor not found')
else:
    r = r.replace(old, new, 1)
p.write_text(r, encoding='utf-8')
# 3) patch kb.html: script + findings wrap
OUT = Path('../outputs').resolve(); KP = OUT/'kp'
h = (OUT/'kb.html').read_text(encoding='utf-8')
s0 = h.index('<script>') + len('<script>'); s1 = h.index('</script>', s0)
S = h[s0:s1]
iC = S.index('window.__OVHIST__ = ') + len('window.__OVHIST__ = ')
dec = json.JSONDecoder(); _, idx = dec.raw_decode(S[iC:])
newJS = Path('_interactive.js').read_text(encoding='utf-8')
S2 = S[:iC+idx] + ';\n' + newJS
h = h[:s0] + S2 + h[s1:]
# wrap findings+issues (only if not already wrapped)
fi = h.find('<div class="sec"><span class="lab">FINDINGS</span>')
di = h.find('<div class="desc" style="margin-top:22px">')
if fi >= 0 and 'data-slot="ISSUES"' not in h[fi:di]:
    chk = h[fi:di]
    h = h[:fi] + '<div data-slot="ISSUES">' + chk + '</div>' + h[di:]
snap = json.load(open(sorted(glob.glob('../outputs/snapshot_*.json'))[-1], encoding='utf-8'))
t5 = json.load(open(KP/'t5.json', encoding='utf-8')); t4 = json.load(open(KP/'t4.json', encoding='utf-8'))
t2 = json.load(open(KP/'t2.json', encoding='utf-8')); fresh = json.load(open(KP/'fresh.json', encoding='utf-8'))
dcheck = json.loads((KP/'data_check.json').read_text(encoding='utf-8'))
gp = snap.get('global_pricing') or {}
fi = h.find('<div data-slot="ISSUES">'); di = h.find('<div class="desc" style="margin-top:22px">')
if fi >= 0 and di > fi:
    h = h[:fi] + '<div data-slot="ISSUES">' + BB.findings(snap, t5, t4, t2, gp) + BB.issues(snap, gp, dcheck, t5) + '</div>' + h[di:]
(OUT/'kb.html').write_text(h, encoding='utf-8')
print('navFilter + ISSUES wrapper patched')
