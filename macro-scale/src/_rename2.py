import sys
sys.stdout.reconfigure(encoding='utf-8')
from pathlib import Path
SRC = Path('.').resolve()
for old, new in [('pm_t7.py','pm_t6.py'),('t7_loo.py','t6_loo.py'),('t7_backtest.py','t6_backtest.py'),
                 ('t7_gold_test.py','t6_gold_test.py'),('chk_t7log.py','chk_t6log.py'),
                 ('chk_t7now.py','chk_t6now.py'),('diag_t7.py','diag_t6.py'),
                 ('t5_cell.py','t4_cell.py'),('t5_flow_trend.py','t4_flow_trend.py'),
                 ('t5_ic_idx.py','t4_ic_idx.py'),('t5_liq_all.py','t4_liq_all.py'),
                 ('t5_liq_test.py','t4_liq_test.py'),('t5_quart.py','t4_quart.py'),
                 ('t5_test.py','t4_test.py')]:
    p = SRC/old
    if p.exists():
        p.rename(SRC/new); print('renamed', old, '->', new)
# kp jsons
KP = SRC.parent/'outputs'/'kp'
for old, new in [('t5.json','t4.json'),('t6.json','t5.json'),('t6us.json','t5us.json'),('t6multi.json','t5multi.json'),
                 ('t5.png','t4.png'),('t6.png','t5.png')]:
    p = KP/old
    if p.exists():
        p.replace(KP/new); print('json', old, '->', new)
