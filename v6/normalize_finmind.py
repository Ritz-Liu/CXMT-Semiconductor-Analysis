"""Combine an authorized V5 normalized CSV and authorized local FinMind JSONs.
No downloading; do not redistribute either result. Manifests checked on input.
"""
import csv, hashlib, json, argparse
from pathlib import Path
from decimal import Decimal as D
p=argparse.ArgumentParser()
p.add_argument('--v5',type=Path,required=True);p.add_argument('--finmind',type=Path,required=True)
p.add_argument('--out',type=Path,required=True);a=p.parse_args()
if a.out.exists():raise ValueError('use fresh output directory')
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
with a.v5.open(encoding='utf-8-sig') as f:
    base=[{k:r[k] for k in ('ticker','date','close')} for r in csv.DictReader(f)]
manifest=json.loads((a.finmind/'manifest.json').read_text()); fin=[]
if len(manifest)!=6 or any('error' in m for m in manifest):raise ValueError('incomplete manifest')
for m in manifest:
    file=a.finmind/m['filename']
    if file.resolve().parent!=a.finmind.resolve():raise ValueError('unsafe filename')
    if sha(file)!=m['sha256']:raise ValueError('FinMind hash mismatch')
    data=json.loads(file.read_text(),parse_float=D)['data']
    if len(data)!=m['rows']:raise ValueError('FinMind row count mismatch')
    ticker='NASDAQ' if m['ticker']=='^IXIC' else m['ticker']
    for r in data:
        if r['stock_id']!=m['ticker']:raise ValueError('ticker mismatch')
        value=D(r.get('close',r.get('Close')))
        if not value.is_finite() or value<=0:raise ValueError('invalid close')
        fin.append(dict(ticker=ticker,date=r['date'],close=str(value)))
supplement=[r for r in fin if r['ticker'] in ('2408','TAIEX') and '2026-06-08'<=r['date']<='2026-12-24']
main=base+supplement
for rows in (main,fin):
    if len({(r['ticker'],r['date']) for r in rows})!=len(rows):raise ValueError('duplicate close')
a.out.mkdir(parents=True)
for name,rows in [('main.csv',main),('early.csv',fin)]:
    with (a.out/name).open('x',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=['ticker','date','close'],lineterminator='\n');w.writeheader()
        w.writerows(sorted(rows,key=lambda x:(x['ticker'],x['date'])))
print(json.dumps({'input_v5_sha256':sha(a.v5),'reference_hash_matches':sha(a.v5)=='3b0e1b74dc2834d2cb1d8f447b76ca8fe7f63b4116e499ac488f1365ec6cb027',
                  'main_rows':len(main),'early_rows':len(fin),'outputs':{f.name:sha(f) for f in a.out.iterdir()}},indent=2))
