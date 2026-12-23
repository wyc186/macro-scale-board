import akshare as ak, pandas as pd
def t(n,f):
    try:
        d=f()
        print(f"OK {n}: shape={d.shape} cols={list(d.columns)[:8]}")
        print("   tail:", str(d.tail(1).values)[:200])
    except Exception as e:
        print(f"FAIL {n}: {str(e)[:100]}")
t("central_bank_balance", lambda: ak.macro_china_central_bank_balance())
t("repo_rate_hist(DR007)", lambda: ak.repo_rate_hist(start_date="20250101", end_date="20261231"))
t("repo_rate_query", lambda: ak.repo_rate_query())
t("shibor_all", lambda: ak.macro_china_shibor_all())
t("rate_interbank SHIBOR隔夜", lambda: ak.rate_interbank(market="上海银行同业拆借市场", symbol="Shibor人民币", indicator="隔夜"))
