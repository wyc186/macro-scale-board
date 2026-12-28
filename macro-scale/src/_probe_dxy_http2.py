import requests,time,sys
sys.stdout.reconfigure(encoding='utf-8')
p={"secid":"100.UDI","klt":"101","fqt":"1","lmt":"50000","end":"20500000","iscca":"1","fields1":"f1,f2,f3,f4,f5,f6,f7,f8","fields2":"f51,f52,f53,f54,f55,f56,f57,f58,f59,f60,f61,f62,f63,f64","ut":"f057cbcbce2a86e2866ab8877db1d059","forcect":"1"}
for i in range(5):
    try:
        r=requests.get("http://push2his.eastmoney.com/api/qt/stock/kline/get",params=p,timeout=30)
        print(i,r.status_code,len(r.content),repr(r.text[:150]))
    except Exception as e: print(i,'ERR',repr(e)[:150])
    time.sleep(4)
