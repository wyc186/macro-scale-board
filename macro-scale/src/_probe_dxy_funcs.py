import akshare as ak, sys
sys.stdout.reconfigure(encoding='utf-8')
names=[n for n in dir(ak) if any(k in n.lower() for k in ['dollar','dxy','usd_index','global_hist','global_spot'])]
print(names[:80])
