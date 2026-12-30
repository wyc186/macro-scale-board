# -*- coding: utf-8 -*-
"""中证1000指增公募版看板：每日更新脚本。
- 拉 004194 / 511880 的累计净值（akshare fund_open_fund_info_em）
- 拉 沪深300 / 中证1000 日线（akshare stock_zh_index_daily）
- 调用 build_public_fund_dashboard.py 重建 dashboard_004194.html
- 记录日志 data/update_log.jsonl

PE/PB：data/csindex_000852_pepb_snapshot_wind.json 是纯 Wind 快照（到 2026-12-25）；每日用 CSIndex indexCsiDsPe 的日度 PE 变化比例 + 中证1000指数收盘价比例外推 PE/PB，写回 csindex_000852_pepb.json。
      这是推断值，不是 Wind 新数据；外推失败会报错，不编造。不做任何交易。
"""
import os, sys, json, subprocess, datetime
from zoneinfo import ZoneInfo
ROOT=os.path.dirname(os.path.abspath(__file__))
DATA=os.path.join(ROOT,'data')
NOW=lambda: datetime.datetime.now(ZoneInfo('Asia/Shanghai')).strftime('%Y-%m-%d %H:%M:%S')

def write_csv_from_ak(a):
    import pandas as pd
    # 004194
    x=a.fund_open_fund_info_em(symbol='004194', indicator='累计净值走势')
    x=x.rename(columns={'净值日期':'date','累计净值':'accum_nav'}); x['date']=pd.to_datetime(x['date']).dt.strftime('%Y-%m-%d')
    x[['date','accum_nav']].to_csv(os.path.join(DATA,'fund_004194_nav.csv'),index=False,encoding='utf-8-sig')
    # 511880
    x=a.fund_open_fund_info_em(symbol='511880', indicator='累计净值走势')
    x=x.rename(columns={'净值日期':'date','累计净值':'accum_nav'}); x['date']=pd.to_datetime(x['date']).dt.strftime('%Y-%m-%d')
    x[['date','accum_nav']].to_csv(os.path.join(DATA,'etf_511880_nav.csv'),index=False,encoding='utf-8-sig')
    # 沪深300
    x=a.stock_zh_index_daily(symbol='sh000300'); x['date']=pd.to_datetime(x['date']).dt.strftime('%Y-%m-%d')
    x.to_csv(os.path.join(DATA,'hs300_daily.csv'),index=False,encoding='utf-8-sig')
    # 中证1000
    x=a.stock_zh_index_daily(symbol='sh000852'); x['date']=pd.to_datetime(x['date']).dt.strftime('%Y-%m-%d')
    x.to_csv(os.path.join(DATA,'csi1000_daily.csv'),index=False,encoding='utf-8-sig')

def read_dates():
    import pandas as pd
    def last(fn):
        x=pd.read_csv(os.path.join(DATA,fn),dtype={'date':str}); return str(x['date'].max())
    v=json.load(open(os.path.join(DATA,'csindex_000852_pepb.json'),encoding='utf-8'))['rows']
    return dict(fund=last('fund_004194_nav.csv'), etf=last('etf_511880_nav.csv'), hs300=last('hs300_daily.csv'),
                csi1000=last('csi1000_daily.csv'), pepb=max(r[0] for r in v))

def extend_pepb():
    """把 Wind PE/PB 快照用官方日度数据续到最新交易日。
    做法：以 Wind 快照最后一行(2026-12-25)为锚，PE 用中证指数官网 indexCsiDsPe 的日度变化比例外推；
    PB 用中证1000指数收盘价比例外推。外推行写回 csindex_000852_pepb.json（原快照另存 snapshot）。"""
    import pandas as pd, requests, shutil
    cur=os.path.join(DATA,'csindex_000852_pepb.json'); snap=os.path.join(DATA,'csindex_000852_pepb_snapshot_wind.json')
    if not os.path.exists(snap): shutil.copy2(cur,snap)
    base=json.load(open(snap,encoding='utf-8')); rows=list(base['rows']); last=rows[-1]; lastd=last[0]; lastymd=lastd.replace('-','')
    c=pd.read_csv(os.path.join(DATA,'csi1000_daily.csv'),dtype={'date':str}).sort_values('date')
    c['ymd']=c['date'].str.replace('-',''); after=c[c.ymd>lastymd].copy()
    if after.empty:
        out={'source':base.get('source',''),'rows':rows,'extended':None}; json.dump(out,open(cur,'w',encoding='utf-8'),ensure_ascii=False)
        return {'added':0,'last':lastd,'method':'no new dates'}
    # CSIndex official daily PE series (field 'peg' = 滚动市盈率)
    m={}; err=''
    try:
        u='https://www.csindex.com.cn/csindex-home/perf/indexCsiDsPe'
        r=requests.get(u,params={'indexCode':'000852','startDate':lastymd,'endDate':str(after.ymd.iloc[-1])},timeout=30); r.raise_for_status(); j=r.json()
        if str(j.get('code'))=='200': m={str(x['tradeDate']):float(x['peg']) for x in j.get('data',[]) if x.get('peg') not in (None,'')}
    except Exception as e: err=str(e)[:250]
    anchor=m.get(lastymd); lastpe=float(last[1]); lastpb=float(last[2]); lastclose=float(c.loc[c.ymd==lastymd,'close'].iloc[0])
    newrows=[]
    for _,row in after.iterrows():
        ym=str(row['ymd']); close=float(row['close']); cr=close/lastclose
        if anchor and ym in m: pe=lastpe*m[ym]/anchor
        else: pe=lastpe*cr
        pb=lastpb*cr
        newrows.append([row['date'], round(pe,4), round(pb,4)])
    method='CSIndex indexCsiDsPe daily ratio + csi1000 close ratio' if anchor else 'csi1000 close ratio only'
    if err: method+='; CSIndex err: '+err
    out={'source':base.get('source','')+' | extrapolated after snapshot via '+method,'rows':rows+newrows,
         'extended':{'anchor_date':lastd,'last_date':newrows[-1][0],'method':method,'added':len(newrows)}}
    json.dump(out,open(cur,'w',encoding='utf-8'),ensure_ascii=False)
    return out['extended']

def main():
    log={'time':NOW()}
    try:
        import akshare as ak
        write_csv_from_ak(ak)
        log['fetch']='ok'
    except Exception as e:
        log['fetch']='error'; log['error']=str(e)[:500]
        print('FETCH ERROR:',e); raise
    try:
        ext=extend_pepb(); log['pepb_extend']=ext; print('PEPB EXTEND', ext)
    except Exception as e:
        log['pepb_extend']='error'; log['pepb_extend_error']=str(e)[:500]; print('PEPB EXTEND ERROR:',e); raise
    ds=read_dates(); log['dates']=ds
    try:
        subprocess.run([sys.executable, os.path.join(ROOT,'build_public_fund_dashboard.py')], cwd=ROOT, check=True)
        subprocess.run([sys.executable, os.path.join(ROOT,'merge_v2_dashboard.py')], cwd=ROOT, check=True)
        log['rebuild']='v2 dashboard + merged dashboard.html'
    except Exception as e:
        log['rebuild']='error'; log['error']=str(e)[:500]; print('BUILD ERROR:',e); raise
    try:
        gp=subprocess.run([sys.executable, os.path.join(ROOT,'publish_github.py')], cwd=ROOT, capture_output=True, text=True, encoding='utf-8', errors='replace')
        if gp.returncode==0:
            log['github']='ok'; print(gp.stdout.strip())
        else:
            log['github']='error'; log['github_error']=(gp.stderr or gp.stdout)[-500:]; print('GITHUB PUBLISH ERROR:', log['github_error'])
    except Exception as e:
        log['github']='error'; log['github_error']=str(e)[:500]; print('GITHUB PUBLISH ERROR:',e)
    with open(os.path.join(DATA,'update_log.jsonl'),'a',encoding='utf-8') as f:
        f.write(json.dumps(log,ensure_ascii=False)+'\n')
    print('UPDATE', log['time'])
    print('dates: fund=%s etf=%s hs300=%s csi1000=%s pepb=%s'%(ds['fund'],ds['etf'],ds['hs300'],ds['csi1000'],ds['pepb']))
    if ds['pepb'] < min(ds['fund'], ds['hs300']):
        print('WARN: 估值 PE/PB 落后于净值/行情 —— 信号只能停在最后有 PE/PB 的日期；不延长。')
    print('dashboard written:', os.path.join(ROOT,'dashboard_004194.html'))
    # summary
    try:
        d=json.load(open(os.path.join(DATA,'v2_dataset.json'),encoding='utf-8'))
        print('data_through:', d['asof'], '| signal_asof:', d.get('signal_asof',d['asof']), '| official_sigdate:', d['sigdate'], '| latest w:', d['w'][-1])
        print('metrics:', json.dumps(d['metrics'][0],ensure_ascii=False))
    except Exception as e: print('summary error',e)

if __name__=='__main__': main()