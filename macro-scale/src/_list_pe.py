import sys
sys.stdout.reconfigure(encoding='utf-8')
import akshare as ak
print([x for x in dir(ak) if ('_pe' in x.lower() or '_pb' in x.lower() or 'value' in x.lower() or 'valuation' in x.lower()) and ('stock' in x or 'index' in x)][:80])
