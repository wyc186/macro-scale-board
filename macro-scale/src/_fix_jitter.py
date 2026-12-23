# -*- coding: utf-8 -*-
import sys, json
sys.stdout.reconfigure(encoding='utf-8')
from pathlib import Path
js = Path('_interactive.js'); s = js.read_text(encoding='utf-8')
a = "  slider.addEventListener('input', function(){ var v = +slider.value; setIdx(v); if (typeof upAll === 'function') upAll(v); });\n  slider.addEventListener('change', function(){ var v = +slider.value; setIdx(v); if (typeof upAll === 'function') upAll(v); });"
b = """  var _raf = null;
  function onSlide(){
    if (_raf) return;
    _raf = requestAnimationFrame(function(){
      _raf = null;
      var v = +slider.value;
      setIdx(v);
      if (typeof up6 === 'function') up6(v);
      if (typeof upAll === 'function') upAll(v);
    });
  }
  slider.addEventListener('input', onSlide);
  slider.addEventListener('change', onSlide);"""
if a not in s:
    print('listener anchor missing')
else:
    s = s.replace(a, b, 1)
s = s.replace("    slider.addEventListener('input', function(){ up6(+slider.value); });\n", "", 1)
js.write_text(s, encoding='utf-8')
# CSS: smooth dot, fix widths
css = ('.ovgdot{animation:ovbreath 3.2s ease-in-out infinite !important;transition:left .10s linear}'
       '.ovcol{flex:0 0 300px;max-width:300px}'
       '.ovhead .ovr b,.ovcap b,.ovbval{font-variant-numeric:tabular-nums}'
       '.ovgcap{min-height:19px}')
h = Path('../outputs/kb.html').read_text(encoding='utf-8')
if '.ovgdot{animation:ovbreath' not in h:
    h = h.replace('</style>', css + '\n</style>', 1)
s0 = h.index('<script>') + len('<script>'); s1 = h.index('</script>', s0)
S = h[s0:s1]
iC = S.index('window.__OVHIST__ = ') + len('window.__OVHIST__ = ')
dec = json.JSONDecoder(); _, idx = dec.raw_decode(S[iC:])
S2 = S[:iC+idx] + ';\n' + Path('_interactive.js').read_text(encoding='utf-8')
h = h[:s0] + S2 + h[s1:]
Path('../outputs/kb.html').write_text(h, encoding='utf-8')
# refresh_board: inject css
p = Path('refresh_board.py'); r = p.read_text(encoding='utf-8')
if '.ovgdot{animation:ovbreath' not in r:
    anchor = "    if 'ovspacing' not in html:"
    ins = ("    if '.ovgdot{animation:ovbreath' not in html:\n"
           "        html = html.replace('</style>', " + repr(css) + " + '\\n</style>')\n")
    if anchor in r:
        r = r.replace(anchor, ins + anchor, 1)
        p.write_text(r, encoding='utf-8'); print('refresh css added')
print('slider jitter fixes applied')
