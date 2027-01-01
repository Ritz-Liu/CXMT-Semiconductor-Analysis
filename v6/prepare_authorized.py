"""Prepare private analysis inputs from independently authorized acquisition files."""
import argparse,csv
from pathlib import Path
from decimal import Decimal
import hashlib
import json

FIRST="2026-06-08"; LAST="2026-12-24"
EXT={"AAPL","MU","NVDA","2408","NASDAQ","TAIEX"}
COUNTS={"CXMT":103,"AMEC":137,"STAR50":137,"AAPL":140,"MU":140,"NVDA":140,
        "NASDAQ":140,"2408":137,"TAIEX":137,"SAMSUNG":138,"SKHYNIX":138,"KOSPI":138}
def read(path): 
    with path.open(encoding="utf-8-sig",newline="") as f:return list(csv.DictReader(f))
def norm(t,d,p,source):
    price=Decimal(str(p))
    if not price.is_finite() or price<=0:raise ValueError(f"Invalid value {t} {d}")
    return dict(ticker=t,date=d,close=f"{price:.2f}",provider=source)
def write(path,rows):
    rows=sorted(rows,key=lambda x:(x["ticker"],x["date"]))
    if len({(x["ticker"],x["date"]) for x in rows})!=len(rows):raise ValueError("Duplicate date")
    with path.open("x",encoding="utf-8",newline="") as f:
        w=csv.DictWriter(f,fieldnames=["ticker","date","close","provider"],lineterminator="\n")
        w.writeheader();w.writerows(rows)
def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument("--eulerpool",type=Path,required=True,help="Private prices.csv produced by fetch_eulerpool.py")
    a.add_argument("--korea",type=Path,required=True,help="Directory containing Cashlogy 005930.csv, 000660.csv, kospi.csv")
    a.add_argument("--out",type=Path,required=True)
    ar=a.parse_args()
    main=[];extended=[]
    for r in read(ar.eulerpool):
        t,d=r["ticker"],r["date"]
        if t in EXT and "2025-11-01"<=d<="2026-12-30":extended.append(norm(t,d,r["close"],"Eulerpool"))
        if FIRST<=d<=LAST:main.append(norm(t,d,r["close"],"Eulerpool"))
    for t,f,c in [("SAMSUNG","005930.csv","close"),("SKHYNIX","000660.csv","close"),("KOSPI","kospi.csv","kospi")]:
        for r in read(ar.korea/f):
            if FIRST<=r["date"]<=LAST:main.append(norm(t,r["date"],r[c],"Cashlogy (FSC/BOK official-source mirror)"))
    n={t:sum(x["ticker"]==t for x in main) for t in COUNTS}
    if n!=COUNTS or len(main)!=1625 or len(extended)!=1728:
        raise ValueError(f"Coverage differs from research snapshot: {n}, {len(main)} main, {len(extended)} supplemental. Review rather than force dates.")
    ar.out.mkdir(exist_ok=False)
    write(ar.out/"main_private.csv",main);write(ar.out/"extended_private.csv",extended)
    print("Validated 1,625 main and 1,728 extended observations. Private output only.")
if __name__=="__main__":main()
