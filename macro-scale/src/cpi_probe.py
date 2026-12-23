import akshare as ak, pandas as pd
def t(n,f):
    try:
        d=f(); print(f"OK {n}: {d.shape} cols={list(d.columns)[:6]}")
        print("   head:", str(d.head(1).values)[:150])
        print("   tail:", str(d.tail(1).values)[:150])
    except Exception as e: print(f"FAIL {n}: {str(e)[:90]}")
t("cpi_yearly", lambda: ak.macro_china_cpi_yearly())
t("cpi_monthly", lambda: ak.macro_china_cpi_monthly())
