import pandas as pd, numpy as np
d=pd.read_pickle("../data/raw/polymarket/daily.pkl")
spx=pd.read_pickle("../data/raw/index/US_INX.pkl")["close"]
spx.index=pd.to_datetime(spx.index)
ret=spx.pct_change()*100
d["date"]=pd.to_datetime(d["date"])
d["ret"]=d["date"].map(lambda x: ret.get(x, np.nan))
d=d.dropna(subset=["ret","p_pre"])
print("n=",len(d))
d["b"]=pd.cut(d["p_pre"],[0,.3,.4,.5,.6,.7,1])
g=d.groupby("b",observed=True).agg(n=("ret","size"), 平均收益=("ret","mean"), 中位=("ret","median"),
                                     上涨率=("ret",lambda x:(x>0).mean()*100))
print(g.round(3).to_string())
print()
print("corr(p_pre, ret) =", round(d["p_pre"].corr(d["ret"]),3))
print("std(ret) =", round(d["ret"].std(),2),"  平均|ret| =", round(d["ret"].abs().mean(),2))
print()
# 极端组 vs 中间组
ext=d[(d.p_pre<=0.3)|(d.p_pre>=0.7)]
mid=d[(d.p_pre>0.3)&(d.p_pre<0.7)]
print(f"两端 n={len(ext)} 平均收益={ext.ret.mean():+.3f}% 胜率={(ext.ret>0).mean()*100:.1f}%")
print(f"中段 n={len(mid)} 平均收益={mid.ret.mean():+.3f}% 胜率={(mid.ret>0).mean()*100:.1f}%")
