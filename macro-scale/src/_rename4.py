import sys
sys.stdout.reconfigure(encoding='utf-8')
from pathlib import Path
OUT = Path('../outputs'); KP = OUT/'kp'
# rotate pngs: old t2(lev)->t3, old t3(KP)->t5, old t5(gate)->t2
for a,b in [('t2.png','_a.png'),('t3.png','_b.png'),('t5.png','_c.png')]:
    (KP/a).rename(KP/b)
(KP/'_c.png').rename(KP/'t2.png')   # gate
(KP/'_a.png').rename(KP/'t3.png')   # lev
(KP/'_b.png').rename(KP/'t5.png')   # KP
print('pngs rotated')
# static kb html head remap
def remap(s):
    s = s.replace("T2", "\x01").replace("T3", "\x02").replace("T5", "\x03")
    s = s.replace("\x01", "T3").replace("\x02", "T5").replace("\x03", "T2")
    s = s.replace("t2", "\x04").replace("t3", "\x05").replace("t5", "\x06")
    s = s.replace("\x04", "t3").replace("\x05", "t5").replace("\x06", "t2")
    return s
h = (OUT/'kb.html').read_text(encoding='utf-8')
i = h.index('<script>')
(OUT/'kb.html').write_text(remap(h[:i]) + h[i:], encoding='utf-8')
print('kb head remapped')
# docs
ROOT = Path('..').resolve()
for f in ['RULES_v1.md','SYSTEM_SPEC.md','PREDICTION_MAP.md','DRILL.md','OPEN_ISSUES.md']:
    p = ROOT/f
    p.write_text(remap(p.read_text(encoding='utf-8')), encoding='utf-8')
    print('doc', f)
