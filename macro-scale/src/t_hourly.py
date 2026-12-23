import requests, pandas as pd
H={"User-Agent":"Mozilla/5.0"}
for name,sym in [("SPX","%5EGSPC"),("GOLD","GC%3DF")]:
    for rng in ["730d","60d"]:
        try:
            j=requests.get(f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}?range={rng}&interval=1h",headers=H,timeout=25).json()
            res=j["chart"]["result"][0]
            ts=pd.to_datetime(res["timestamp"],unit="s",utc=True)
            print(name,rng,"n=",len(ts),ts.min(),"->",ts.max())
            break
        except Exception as e:
            print(name,rng,"FAIL",str(e)[:60])
