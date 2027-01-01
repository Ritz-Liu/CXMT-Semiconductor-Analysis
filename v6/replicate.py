"""Offline portable CXMT V6 calculations from lawfully obtained normalized closes.

No downloads, no provider credentials, no silent input replacement. Output
directory must be fresh. The synthetic fixture demonstrates calculations only.
"""
import argparse, csv, hashlib, json
from collections import defaultdict
from datetime import date
from decimal import Decimal as D, getcontext
from pathlib import Path
from statistics import stdev, median
getcontext().prec=40

BENCH={'CXMT':'STAR50','AMEC':'STAR50','SAMSUNG':'KOSPI','SKHYNIX':'KOSPI','MU':'NASDAQ','AAPL':'NASDAQ','NVDA':'NASDAQ','2408':'TAIEX'}
GROUPS={'issuer':['CXMT'],'direct DRAM peers':['SAMSUNG','SKHYNIX','MU','2408'],'upstream':['AMEC'],'downstream':['AAPL','NVDA']}
EVENT='2026-07-27'; END='2026-12-24'; PRIOR='2026-07-24'
ENDS=['2026-08-24','2026-10-27',END]
EARLY='2026-05-26'; SPLIT='2026-12-11'

def check(flag,msg):
    if not flag: raise ValueError(msg)

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def read(path):
    data=defaultdict(dict)
    with path.open(encoding='utf-8-sig',newline='') as f:
        r=csv.DictReader(f)
        check({'ticker','date','close'}<=set(r.fieldnames or []),'missing ticker,date,close columns')
        for row in r:
            t,d=row['ticker'],row['date']
            v=D(row['close'])
            check(date.fromisoformat(d).isoformat()==d and date.fromisoformat(d).weekday()<5,'invalid local trading date '+d)
            check(v.is_finite() and v>0,'non-positive or invalid close')
            check(d not in data[t],f'duplicate observation {t} {d}')
            data[t][d]=v
    return dict(data)

def pct(p,a,b): return (p[b]/p[a]-1)*100

def dr(p,q,ds):return [(p[y]/p[x]-q[y]/q[x])*100 for x,y in zip(ds,ds[1:])]

def row_summary(t,b,label,ds,p,q):
    a,z=ds[0],ds[-1]
    rs,rb=pct(p,a,z),pct(q,a,z)
    return {'ticker':t,'benchmark':b,'window':label,'start_close':a,'end_close':z,'return_intervals':len(ds)-1,
            'stock_return_pct':rs,'index_return_pct':rb,'difference_pp':rs-rb,
            'daily_relative_sd_pp':stdev(dr(p,q,ds)) if len(ds)>2 else ''}

def fmt(v):return f'{v:.8f}' if isinstance(v,D) else v

def write(out,name,rows):
    if not rows:return
    with (out/name).open('x',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader()
        for row in rows:w.writerow({k:fmt(v) for k,v in row.items()})

def run(prices,early_prices,out):
    check(not out.exists(),'fresh output directory required')
    p=read(prices); e=read(early_prices) if early_prices else {}
    check(set(BENCH)|set(BENCH.values())<=set(p),'missing main stock/index series')
    window=[]; recent=[]; older=[]; endpoints=[]; groups=[]; path=[]; segments=[]; robustness=[]
    for t,b in BENCH.items():
        s,q=p[t],p[b]
        ds=sorted(d for d in s if d<=END)
        # CXMT itself begins trading at event; incumbent and benchmark must have equal dates in chosen sample.
        check(ds and ds[-1]==END and EVENT in ds,f'missing event/cutoff {t}')
        check(ds==sorted(d for d in q if ds[0]<=d<=END),f'calendar mismatch {t}/{b}')
        pre=[d for d in ds if d<EVENT]; post=[d for d in ds if d>=EVENT]
        for i,d in enumerate(post):
            rs,rb=pct(s,EVENT,d),pct(q,EVENT,d)
            path.append({'ticker':t,'benchmark':b,'date':d,'session_after_listing':i,
                         'stock_cum_price_return_pct':rs,'benchmark_cum_price_return_pct':rb,'difference_pp':rs-rb})
        if t=='CXMT':
            for k in (20,60):check(len(post)>k,'insufficient issuer post data')
            for k in (20,60):window.append(row_summary(t,b,'after_first_close_t+'+str(k),post[:k+1],s,q))
        else:
            check(len(pre)>=21 and len(post)>=61,f'insufficient fixed-window coverage {t}')
            phase=[('pre20',pre[-21:]),('initial5',pre[-1:]+post[:5]),('initial20',pre[-1:]+post[:20]),
                   ('initial60',pre[-1:]+post[:60]),('late20',post[-21:])]
            for label,dd in phase:window.append(row_summary(t,b,label,dd,s,q))
            pre_r=dr(s,q,pre); initial=stdev(dr(s,q,pre[-1:]+post[:20]))
            dist=[stdev(pre_r[i:i+20]) for i in range(len(pre_r)-19)]
            recent.append(dict(ticker=t,benchmark=b,reference='available pre-listing',n_returns=len(pre_r),n_windows=len(dist),
                               pre_last20_sd=dist[-1],min_sd=min(dist),median_sd=median(dist),max_sd=max(dist),
                               initial20_sd=initial,windows_below=sum(x<initial for x in dist)))
            if t in ('SAMSUNG','SKHYNIX'):
                pre_d=dict(zip(pre[-20:],dr(s,q,pre[-21:])))
                post_d=dict(zip(post[:20],dr(s,q,pre[-1:]+post[:20])))
                pdays={'2026-07-07','2026-07-13'};qdays={'2026-07-28','2026-07-29'}
                check(pdays<=pre_d.keys() and qdays<=post_d.keys(),'missing Korean exclusion date')
                a=stdev([v for d,v in pre_d.items() if d not in pdays]);z=stdev([v for d,v in post_d.items() if d not in qdays])
                robustness.append(dict(ticker=t,pre18_sd_pp=a,initial18_sd_pp=z,change_pp=z-a))
        for d in ENDS:
            check(d in s and d in q,f'missing common endpoint {t} {d}')
            rs,rb=pct(s,EVENT,d),pct(q,EVENT,d)
            endpoints.append(dict(ticker=t,benchmark=b,base_close=EVENT,end_close=d,stock_return_pct=rs,index_return_pct=rb,difference_pp=rs-rb))
        if t in ('CXMT','AMEC'):
            for a,z in ((EVENT,SPLIT),(SPLIT,END),(EVENT,END)):
                rs,rb=pct(s,a,z),pct(q,a,z)
                segments.append(dict(ticker=t,benchmark=b,base_close=a,end_close=z,stock_return_pct=rs,index_return_pct=rb,difference_pp=rs-rb))
    for end in ENDS:
        r={x['ticker']:x['difference_pp'] for x in endpoints if x['end_close']==end}
        for group,ts in GROUPS.items():
            values=[r[t] for t in ts]
            groups.append(dict(group=group,base_close=EVENT,end_close=end,n=len(ts),positive=sum(x>0 for x in values),
                               negative=sum(x<0 for x in values),zero=sum(x==0 for x in values),mean_pp=sum(values)/len(values),
                               min_pp=min(values),max_pp=max(values),range_pp=max(values)-min(values)))
    if e:
        for t,b in [('2408','TAIEX'),('MU','NASDAQ'),('AAPL','NASDAQ'),('NVDA','NASDAQ')]:
            check(t in e and b in e, 'missing extended series')
            s,q=e[t],e[b];ds=sorted(s)
            check(ds==sorted(q),f'extended calendar mismatch {t}/{b}')
            earlier=[x for x in ds if x<=EARLY][-121:]
            check(len(earlier)==121,'not enough early baseline closes')
            v=dr(s,q,earlier);dd=[stdev(v[i:i+20]) for i in range(101)]
            pre=[x for x in ds if x<EVENT];post=[x for x in ds if EVENT<=x<=END]
            check(len(pre)>=21 and len(post)>=61,'extended window coverage')
            init=stdev(dr(s,q,pre[-1:]+post[:20]))
            older.append(dict(ticker=t,benchmark=b,reference_start=earlier[0],reference_end=earlier[-1],
                              n_returns=120,n_windows=101,initial20_sd_pp=init,windows_below=sum(x<init for x in dd)))
    out.mkdir(parents=True)
    for name,rows in [('fixed_windows.csv',window),('recent_rolling.csv',recent),('early_rolling.csv',older),
                      ('common_date_firms.csv',endpoints),('common_date_groups.csv',groups),('aftermarket_paths.csv',path),
                      ('star50_segments.csv',segments),('krx_cb_sensitivity.csv',robustness)]:write(out,name,rows)
    manifest={'design':'price-only local closes; descriptive comparison, not abnormal return or causal event study',
              'input_sha256':{'main':sha(prices),'early':sha(early_prices) if early_prices else None},
              'output_sha256':{f.name:sha(f) for f in sorted(out.iterdir())}}
    (out/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8')
    return manifest

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--prices',type=Path,required=True)
    p.add_argument('--early-prices',type=Path);p.add_argument('--out',type=Path,required=True)
    a=p.parse_args();print(json.dumps(run(a.prices,a.early_prices,a.out),indent=2))
