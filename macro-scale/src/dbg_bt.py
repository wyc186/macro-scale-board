import traceback, pandas as pd
from util import read_cache
import balances as B
d0=pd.Timestamp("2021-01-29")
b=read_cache("bonds").loc[:d0]; m=read_cache("margin").loc[:d0]; f=read_cache("futures").loc[:d0]
i=read_cache("index").loc[:d0]; pe=read_cache("pe300").loc[:d0]; pb=read_cache("all_pb").loc[:d0]
fl=read_cache("etf_flow").loc[:d0]; nf=read_cache("newfund").loc[:d0]; dxy=read_cache("dxy")["dxy"].loc[:d0]
for name,fn in [("t1",lambda: B.t1(b,dxy,None)),("t3",lambda: B.t3(m)),("t5",lambda: B.t5(f)),
                ("t4",lambda: B.t4(i,pd.DataFrame(columns=["high20","low20"]))),("t4",lambda: B.t4(fl,m,nf)),
                ("t2",lambda: B.t2(pe,pb,b["cn10"]))]:
    try:
        r=fn(); print(name,"OK",r["score"],r["direction"])
    except Exception as e:
        print(name,"FAIL",type(e).__name__,str(e)[:80])
        traceback.print_exc(limit=3)
