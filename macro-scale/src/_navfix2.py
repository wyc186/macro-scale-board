# -*- coding: utf-8 -*-
import sys
sys.stdout.reconfigure(encoding='utf-8')
from pathlib import Path
js = Path('_interactive.js'); old = js.read_text(encoding='utf-8'); s = old
bad = "    if (!/nav=/.test(location.hash || '')) { navFilter(''); }\n  const ov = document.getElementById('ov');\n    document.getElementById('ovtitle')"
good = "  const ov = document.getElementById('ov');\n    document.getElementById('ovtitle')"
if bad not in s:
    print('misplaced block not found')
else:
    s = s.replace(bad, good, 1)
tail_old = "    if (li) li.click();\n  }\n  const ov = document.getElementById('ov');\n  ov.addEventListener("
tail_new = "    if (li) li.click();\n  }\n  if (!/nav=/.test(location.hash || '')) { navFilter(''); }\n  const ov = document.getElementById('ov');\n  ov.addEventListener("
if tail_old not in s:
    print('tail anchor not found')
else:
    s = s.replace(tail_old, tail_new, 1)
js.write_text(s, encoding='utf-8')
h = Path('../outputs/kb.html').read_text(encoding='utf-8')
if old in h:
    h = h.replace(old, s, 1); Path('../outputs/kb.html').write_text(h, encoding='utf-8'); print('html js re-patched')
else:
    print('old js missing in html')
print('ok', 'navFilter' in s, s.count("navFilter('');"))
