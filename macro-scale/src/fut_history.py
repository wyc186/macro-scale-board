import sys
try: sys.stdout.reconfigure(encoding="utf-8")
except: pass
import akshare as ak, pandas as pd
syms = ["CU0","AL0","ZN0","AU0","AG0","RB0","I0","J0","JM0","M0","Y0","P0","SR0","CF0","TA0","MA0","L0","V0","RU0","SC0"]
out = []
for s in syms:
    try:
        d = ak.futures_main_sina(symbol=s, start_date="20050101", end_date="20070101")
        if len(d):
            out.append((s, str(pd.to_datetime(d.iloc[0]["日期"]).date()), len(d)))
        else:
            out.append((s, "-", 0))
    except Exception as e:
        out.append((s, "ERR", 0))
for s, d, n in out:
    print("%-5s 最早 %s  (2005-2006 样本 %d)" % (s, d, n))