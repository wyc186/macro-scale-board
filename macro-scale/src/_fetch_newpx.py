import sys
sys.stdout.reconfigure(encoding='utf-8')
import fetch
from config import RAW
for c in ['513500','513100','520870','501312']:
    try:
        r = fetch._one_etf_px(c)
        print(c, r)
    except Exception as e:
        print(c, 'FAIL', str(e)[:100])
