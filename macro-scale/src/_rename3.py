import sys
sys.stdout.reconfigure(encoding='utf-8')
from pathlib import Path
SRC = Path('.').resolve()
def remap(s):
    s = s.replace("T2", "\x01").replace("T3", "\x02").replace("T5", "\x03")
    s = s.replace("\x01", "T3").replace("\x02", "T5").replace("\x03", "T2")
    s = s.replace("t2", "\x04").replace("t3", "\x05").replace("t5", "\x06")
    s = s.replace("\x04", "t3").replace("\x05", "t5").replace("\x06", "t2")
    return s
n = 0
for f in sorted(SRC.glob('*.py')):
    if f.name.startswith('_'): continue
    t = f.read_text(encoding='utf-8'); t2 = remap(t)
    if t2 != t: f.write_text(t2, encoding='utf-8'); n += 1
print('remapped py', n)
# export file renames (via temp)
for old, new in [('export_t5.py','_tmp_e_gate.py'), ('export_t2.py','_tmp_e_lev.py'), ('export_t3.py','_tmp_e_kp.py')]:
    (SRC/old).rename(SRC/new)
(SRC/'_tmp_e_gate.py').rename(SRC/'export_t2.py')
(SRC/'_tmp_e_lev.py').rename(SRC/'export_t3.py')
(SRC/'_tmp_e_kp.py').rename(SRC/'export_t5.py')
for old, new in [('export_t5_us.py','export_t2_us.py'), ('export_t5_multi.py','export_t2_multi.py')]:
    p = SRC/old
    if p.exists(): p.rename(SRC/new)
print('exports renamed')
# kp json/png
KP = SRC.parent/'outputs'/'kp'
for old, new in [('t5.json','_t5.tmp'), ('t2.json','_t2.tmp'), ('t3.json','_t3.tmp')]:
    (KP/old).rename(KP/new)
(KP/'_t5.tmp').rename(KP/'t2.json'); (KP/'_t2.tmp').rename(KP/'t3.json'); (KP/'_t3.tmp').rename(KP/'t5.json')
for old, new in [('t5us.json','t2us.json'), ('t5multi.json','t2multi.json'), ('t5.png','t2.png'), ('t2.png','t3.png'), ('t3.png','t5.png')]:
    if (KP/old).exists(): (KP/old).rename(KP/new)
print('kp files renamed')
# static kb html head
h = (SRC.parent/'outputs'/'kb.html').read_text(encoding='utf-8')
i = h.index('<script>')
(SRC.parent/'outputs'/'kb.html').write_text(remap(h[:i]) + h[i:], encoding='utf-8')
print('kb html remapped')
