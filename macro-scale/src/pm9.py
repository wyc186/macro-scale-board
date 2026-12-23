import pandas as pd, requests, json, datetime
H={"User-Agent":"Mozilla/5.0","Accept":"application/json"}
df=pd.read_pickle("../data/raw/polymarket/events.pkl")
row=df.iloc[-3]
print("event:",row["event"],"| start",row["start"],"| end",row["end"])
st=int(pd.Timestamp(row["start"]).timestamp()); en=int(pd.Timestamp(row["end"]).timestamp())
print("epoch",st,en)
for params in [
  {"market":row["tok_up"],"startTs":st,"endTs":en,"fidelity":60},
  {"market":row["tok_up"],"startTs":st,"endTs":en,"fidelity":1},
  {"market":row["tok_up"],"interval":"all","fidelity":60},
]:
    r=requests.get("https://clob.polymarket.com/prices-history",params=params,headers=H,timeout=25)
    try: h=r.json().get("history",[])
    except: h=[]
    if h:
        ts=pd.to_datetime([x["t"] for x in h],unit="s",utc=True)
        print(params.get("fidelity"),"interval",params.get("interval"),"n=",len(h),ts[0],"->",ts[-1],"p range",min(x["p"] for x in h),max(x["p"] for x in h))
    else:
        print(params,"EMPTY",r.status_code, r.text[:100])
