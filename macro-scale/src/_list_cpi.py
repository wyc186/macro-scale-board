import sys
sys.stdout.reconfigure(encoding='utf-8')
import akshare as ak
print([x for x in dir(ak) if ('cpi' in x.lower() or 'ppi' in x.lower())])
