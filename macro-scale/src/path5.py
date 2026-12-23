import pandas as pd, numpy as np
d=pd.read_pickle("../data/raw/polymarket/path2.pkl")
d["strength"]=(d.p_dec-0.5).abs(); d["hit"]=((d.p_dec>0.5)==(d.realized_up==1)).astype(float)
band=d[(d.strength>=0.20)&(d.strength<=0.35)].copy()
band["ef"]=pd.qcut(band.eff_pre,3,labels=["来回震荡","中","单边漂移"])
print("== 同强度带内，看路径效率 ==")
print(band.groupby("ef",observed=True).agg(n=("hit","size"),命中=("hit",lambda x:round(x.mean()*100,1)),
      强度=("strength",lambda x:round(x.mean(),3)),波动=("p_vol_pre",lambda x:round(x.mean(),3))).to_string())
print()
print("== 二维：强度 × 波动（命中率%）==")
d["sb"]=pd.cut(d.strength,[0,0.1,0.2,0.35,0.5],labels=["<10pp","10-20","20-35","35+ pp"])
d["vb"]=pd.qcut(d.p_vol_pre,3,labels=["低波","中波","高波"])
t=d.pivot_table(index="sb",columns="vb",values="hit",aggfunc="mean",observed=True)*100
n=d.pivot_table(index="sb",columns="vb",values="hit",aggfunc="size",observed=True)
print(t.round(1).to_string())
print()
print("样本数：")
print(n.to_string())
