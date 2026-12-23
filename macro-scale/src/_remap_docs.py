import sys
sys.stdout.reconfigure(encoding='utf-8')
from pathlib import Path
ROOT = Path('..').resolve()
def remap(s):
    s = s.replace("T7", "\x01").replace("T6", "\x02").replace("T5", "\x03")
    s = s.replace("\x01", "T6").replace("\x02", "T5").replace("\x03", "T4")
    return s
for f in ['RULES_v1.md','SYSTEM_SPEC.md','PREDICTION_MAP.md','DRILL.md','OPEN_ISSUES.md']:
    p = ROOT/f
    t = p.read_text(encoding='utf-8')
    p.write_text(remap(t), encoding='utf-8')
    print('remapped', f)
