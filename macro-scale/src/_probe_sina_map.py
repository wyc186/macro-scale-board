import akshare as ak, sys
sys.stdout.reconfigure(encoding='utf-8')
try:
    from akshare.index.index_global_sina import index_global_sina_symbol_map
    print([ (k,v) for k,v in index_global_sina_symbol_map.items() if '美元' in k or 'DXY' in v.upper() or 'DINIW' in v.upper()][:10])
except Exception as e: print('map err', e)
t=ak.index_global_name_table(); print(t.head(10).to_string()); print(t.shape)
