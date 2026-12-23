import sys, re
sys.stdout.reconfigure(encoding='utf-8')
from pathlib import Path
SRC = Path('.').resolve()
def remap(s):
    s = s.replace("T7", "\x01").replace("T6", "\x02").replace("T5", "\x03")
    s = s.replace("\x01", "T6").replace("\x02", "T5").replace("\x03", "T4")
    s = s.replace("t7", "\x04").replace("t6", "\x05").replace("t5", "\x06")
    s = s.replace("\x04", "t6").replace("\x05", "t5").replace("\x06", "t4")
    return s
n = 0
for f in sorted(SRC.glob('*.py')):
    if f.name.startswith('_'):  # 临时脚本跳过
        continue
    t = f.read_text(encoding='utf-8')
    t2 = remap(t)
    if t2 != t:
        f.write_text(t2, encoding='utf-8'); n += 1
print('rewritten', n, 'files')
# rename export files (in this order!)
for old, new in [('export_t5.py', 'export_t4.py'), ('export_t6.py', 'export_t5.py'),
                 ('export_t6_us.py', 'export_t5_us.py'), ('export_t6_multi.py', 'export_t5_multi.py')]:
    p = SRC / old
    if p.exists():
        p.rename(SRC / new); print('renamed', old, '->', new)
    else:
        print('missing', old)
