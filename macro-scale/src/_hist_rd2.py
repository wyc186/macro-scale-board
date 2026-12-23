import sys
sys.stdout.reconfigure(encoding='utf-8')
from pathlib import Path
p = Path('export_hist_balances.py'); s = p.read_text(encoding='utf-8')
s = s.replace('    # ---- 总天平（近似：用当前置信度权重回算；最后一点用快照真值覆盖）----\n    try:',
              '    # ---- 总天平（近似：用当前置信度权重回算；最后一点用快照真值覆盖）----\n    _hist_extra = {}\n    try:', 1)
s = s.replace('globals()["_hist_extra"] = {"R": R, "D": D, "scen": SC, "w": wts}',
              '_hist_extra = {"R": R, "D": D, "scen": SC, "w": wts}', 1)
p.write_text(s, encoding='utf-8')
print('fixed')
