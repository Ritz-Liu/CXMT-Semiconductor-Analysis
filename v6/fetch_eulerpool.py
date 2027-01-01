"""CXMT V6 authorized academic source: Eulerpool's documented API, never scrape website data.

For authorized academic access only; no raw data is included with this script.
Supply a private EULERPOOL_API_KEY environment variable or enter it in a
non-echoing prompt. Do not publish response files without applicable permission.
Output directory must not exist. Source-specific price basis is retained.
"""
from __future__ import annotations
import argparse, csv, datetime as dt, getpass, hashlib, json, os
from pathlib import Path
from urllib.parse import urlencode, quote
from urllib.request import Request, urlopen
from urllib.error import HTTPError

BASE = "https://api.eulerpool.com/api/1"
START_EXT = "2025-11-01"
START_V5 = "2026-06-08"
END = "2026-12-24"
END_EXT = "2026-12-30"
EQUITIES = {
    "CXMT": ("688825.SS", "CN", "CNY", "2026-07-27", "unadjusted_close"),
    "AMEC": ("688012.SS", "CN", "CNY", START_V5, "unadjusted_close"),
    "AAPL": ("AAPL", "US", "USD", START_EXT, "close"),
    "MU": ("MU", "US", "USD", START_EXT, "close"),
    "NVDA": ("NVDA", "US", "USD", START_EXT, "close"),
    "2408": ("2408.TW", "TW", "TWD", START_EXT, "unadjusted_close"),
}
INDEXES = {
    "NASDAQ": ("IXIC", "US", "USD", START_EXT),
    "TAIEX": ("TWII", "TW", "TWD", START_EXT),
}
def normalize(ticker, market, currency, rows, field, *, start, end):
    out = []
    seen = set()
    for r in rows:
        date = r.get("date")
        if not date and "timestamp" in r:
            date = dt.datetime.fromtimestamp(r["timestamp"]/1000, timezone_utc()).date().isoformat()
        if date is None or not start <= date <= end or date in seen:
            raise ValueError(f"{ticker}: missing, out-of-range or duplicate date: {date}")
        seen.add(date)
        if r.get("currency", currency) != currency:
            raise ValueError(f"{ticker}: unexpected currency")
        if field not in r or r[field] is None or float(r[field]) <= 0:
            raise ValueError(f"{ticker}: missing or invalid {field} on {date}; no silent substitution")
        if r.get("final", True) is not True:
            raise ValueError(f"{ticker}: provisional session {date}")
        out.append({"ticker":ticker,"date":date,"market":market,"currency":currency,
                    "provider":"Eulerpool","field":field,"price_basis":("split-adjusted close; no dividends" if field=="close" and market=="US" and ticker!="NASDAQ" else "as-traded ordinary close or price index"),"close":format(float(r[field]),".2f")})
    if not out: raise ValueError(f"{ticker}: no data")
    return sorted(out,key=lambda r:r["date"])
def timezone_utc(): return dt.timezone.utc
def fetch(key,path,params):
    url=BASE+path+"?"+urlencode(params)
    try:
        with urlopen(Request(url,headers={"Authorization":"Bearer "+key,"Accept":"application/json"}),timeout=45) as r:
            data=r.read()
        return data,json.loads(data)
    except HTTPError as e:
        raise RuntimeError(f"API endpoint {path}: HTTP {e.code}; stop and inspect entitlement.") from None
def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument("--out",required=True,type=Path)
    a.add_argument("--authorization-confirmed",action="store_true",help="Confirm the plan permits this research use. No authorization is inferred.")
    args=a.parse_args()
    if not args.authorization_confirmed:
        a.error("Confirm suitable data permissions before fetching a formal replication archive.")
    key=os.environ.get("EULERPOOL_API_KEY") or getpass.getpass("Eulerpool API key (not logged): ")
    if not key: a.error("An API key is required.")
    args.out.mkdir(exist_ok=False)
    manifest=[]; all_rows=[]
    def record(t, market, currency, start, path, params, field, transform):
        end=params["to"]
        raw,obj=fetch(key,path,params)
        rows=transform(obj)
        data=normalize(t,market,currency,rows,field,start=start,end=end)
        fn=args.out/f"{t}.json"; fn.write_bytes(raw)
        manifest.append({"ticker":t,"endpoint":path,"query":params,"field":field,
                         "rows":len(data),"first_date":data[0]["date"],"last_date":data[-1]["date"],
                         "retrieved_utc":dt.datetime.now(timezone_utc()).isoformat(),"raw_sha256":hashlib.sha256(raw).hexdigest()})
        all_rows.extend(data)
    for t,(ident,market,currency,start,field) in EQUITIES.items():
        record(t,market,currency,start,"/equity/candles/"+quote(ident,safe=""),
               {"from":start,"to":END_EXT if start==START_EXT else END},field,lambda obj:obj)
    for t,(ident,market,currency,start) in INDEXES.items():
        def extract(o,ident=ident):
            if o.get("symbol")!=ident or o.get("variant") not in (None,"price","PR"):
                raise ValueError("Index identity/variant mismatch")
            return o["quotes"]
        record(t,market,currency,start,"/index/quotes/"+quote(ident,safe=""),
               {"from":start,"to":END_EXT},"price",extract)
    def star(o):
        if any(str(r.get("index_code"))!="000688" or r.get("provider")!="CSI" for r in o):
            raise ValueError("STAR50 provider/code mismatch")
        return o
    record("STAR50","CN","CNY",START_V5,"/market/index-levels",
           {"provider":"CSI","index_code":"000688","from":START_V5,"to":END,"limit":500},"close",star)
    f=args.out/"prices.csv"
    with f.open("w",newline="",encoding="utf-8") as o:
        w=csv.DictWriter(o,fieldnames=["ticker","date","market","currency","provider","field","price_basis","close"])
        w.writeheader();w.writerows(sorted(all_rows,key=lambda r:(r["ticker"],r["date"])))
    (args.out/"manifest.json").write_text(json.dumps({"provider":"Eulerpool","series":manifest,
        "normalized_sha256":hashlib.sha256(f.read_bytes()).hexdigest(),
        "data_policy":"Private input; do not redistribute unless expressly licensed."},indent=2),encoding="utf-8")
    print(f"Retrieved {len(manifest)} series; {len(all_rows)} observations. Manifest saved.")
if __name__=="__main__":main()
