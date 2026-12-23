import akshare as ak
names=dir(ak)
for kw in ["repo","reverse","open_market","fiscal","central_bank","shibor","interbank","deposit","lpr","mlf","reserve"]:
    hits=[n for n in names if kw in n.lower()]
    if hits: print(kw, "->", hits[:10])
