import sys
sys.stdout.reconfigure(encoding='utf-8')
from pathlib import Path
n=0
for f in sorted(Path('.').glob('*.py')):
    if f.name.startswith('_'): continue
    t = f.read_text(encoding='utf-8')
    t2 = t.replace('cur_past5','cur_past6').replace('past5_now','past6_now').replace('past5','past6')
    if t2 != t:
        f.write_text(t2, encoding='utf-8'); n += 1
print('fixed past5->past6 in', n, 'files')
