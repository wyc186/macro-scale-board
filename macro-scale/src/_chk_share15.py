import sys
sys.stdout.reconfigure(encoding='utf-8')
import fetch
try:
    r = fetch._share_one('20261215')
    print('ok', str(r)[:200])
except Exception as e:
    print('fail', str(e)[:200])
