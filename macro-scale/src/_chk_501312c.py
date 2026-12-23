import sys, json
sys.stdout.reconfigure(encoding='utf-8')
import requests
H={"User-Agent":"Mozilla/5.0"}
# Sina kline
try:
    r=requests.get("https://money.finance.sina.com.cn/quotes_service/api/json_v2.php/CN_MarketData.getKLineData?symbol=sh501312&scale=240&ma=no&datalen=500",headers=H,timeout=20)
    print('sina', r.status_code, len(r.text)); print(r.text[:200])
except Exception as e:
    print('sina fail', str(e)[:100])
# Tencent
try:
    r=requests.get("https://web.ifzq.gtimg.cn/appstock/app/fqkline/get?param=sh501312,day,,,500,qfq",headers=H,timeout=20)
    print('qq', r.status_code, len(r.text)); print(r.text[:200])
except Exception as e:
    print('qq fail', str(e)[:100])
