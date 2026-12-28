import akshare as ak, sys
sys.stdout.reconfigure(encoding='utf-8')
try:
    t=ak.index_global_name_table()
    print(t.columns.tolist()); print(t[t.astype(str).apply(lambda r: r.str.contains('美元|USD|DXY', case=False).any(), axis=1)].to_string()[:800])
except Exception as e: print('ERR', repr(e)[:200])
