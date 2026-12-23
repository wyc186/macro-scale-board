import akshare as ak, pandas as pd
for name, fn in [("cpi", lambda: ak.macro_china_cpi()), ("ppi_yearly", lambda: ak.macro_china_ppi_yearly())]:
    try:
        d = fn()
        print(f"OK {name}: {d.shape} cols={list(d.columns)[:8]}")
        print("   tail:")
        print(d.tail(3).to_string()[:400])
    except Exception as e:
        print(f"FAIL {name}: {str(e)[:100]}")
