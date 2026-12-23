import pandas as pd, numpy as np, akshare as ak
PM="../data/raw/polymarket/"
d=pd.read_pickle(PM+"path2.pkl")
d["strength"]=(d.p_dec-0.5).abs()
d["hit"]=((d.p_dec>0.5)==(d.realized_up==1)).astype(float)

print("== 控制强度后看波动（|p-.5| 在 0.20~0.35 的样本）==")
band=d[(d.strength>=0.20)&(d.strength<=0.35)].copy()
band["vt"]=pd.qcut(band.p_vol_pre,3,labels=["低波","中波","高波"])
print(band.groupby("vt",observed=True).agg(n=("hit","size"),命中=("hit",lambda x:round(x.mean()*100,1)),
      强度=("strength",lambda x:round(x.mean(),3)),波动=("p_vol_pre",lambda x:round(x.mean(),3))).to_string())

print()
print("== 收益幅度：p_vol_pre 是否预示当日振幅 ==")
px={}
for name,code in [("SPX",".INX"),("NDX",".NDX")]:
    try:
        t=ak.index_us_stock_sina(symbol=code); t["date"]=pd.to_datetime(t["date"])
        px[name]=t.set_index("date")["close"]
        print(name,"ok",len(t))
    except Exception as e:
        print(name,"fail",str(e)[:60])
for name,s in px.items():
    ret=s.pct_change().abs()*100
    ret.index=pd.to_datetime(ret.index).date
    sub=d[d.asset==name].copy()
    sub["absret"]=sub["date"].map(ret)
    sub=sub.dropna(subset=["absret"])
    if len(sub)>30:
        print(f"{name}: n={len(sub)} corr(p_vol_pre,|ret|)={sub.p_vol_pre.corr(sub.absret):.3f}  corr(strength,|ret|)={sub.strength.corr(sub.absret):.3f}")
        sub["vq"]=pd.qcut(sub.p_vol_pre,3,labels=["低","中","高"])
        print(sub.groupby("vq",observed=True).agg(n=("absret","size"),平均绝对收益=("absret",lambda x:round(x.mean(),3))).to_string())
