import sys
sys.stdout.reconfigure(encoding='utf-8')
import akshare as ak
print([n for n in dir(ak) if 'fund' in n.lower() and ('share' in n.lower() or 'scale' in n.lower() or 'info' in n.lower())][:40])
