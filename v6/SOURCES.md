# Acquisition and use boundaries

The analysis uses local closing prices, not a dividend-inclusive return series.
Do not bypass paywalls, CAPTCHAs, access controls, rate limits or provider terms.
A website or API being public is not permission to collect automatically or
redistribute. This package does not claim original or third-party derivative
publication permission. Privately save only files you lawfully access using a
provider's available export/license method. Contact the provider for permissions
if the prescribed access is unavailable. If a substitute is used, label its
identity, date, price basis and differences; do not present as an exact match.

| Study symbol | Provider used in frozen V5 | Acquisition route (subject to provider terms) and field |
|---|---|---|
| CXMT 688825.SH; AMEC 688012.SH; STAR50 000688.SH | Tencent Finance | https://stockapp.finance.qq.com/ ; licensed historic daily ordinary unadjusted close. Original daily JSON close was third positional field (day[2]). Alternative SSE official market data https://www.sse.com.cn/market/ ; not necessarily identical. |
| AAPL; MU; NVDA | Yahoo Finance | https://finance.yahoo.com/quote/AAPL/history/ (replace AAPL with MU or NVDA); historical Close (split-adjusted, exclude dividends), not Adj Close. Access subject to https://legal.yahoo.com/us/en/yahoo/terms/otos/index.html . |
| Samsung 005930; SK hynix 000660 | Korea Exchange (KRX) | https://data.krx.co.kr/ ; authorized daily whole-market or individual-security regular-session close; TDD_CLSPRC in KRX data, local dates. Do not use an NXT/after-market quote as regular-close substitute. |
| KOSPI | Naver Finance | https://finance.naver.com/ ; historic KOSPI price index close. KRX official index export (same regular-session index) may serve as independent check, with differences recorded. |
| NASDAQ | FRED NASDAQCOM | https://fred.stlouisfed.org/series/NASDAQCOM ; permitted series export, daily close, omit missing marks; review source notes/terms https://fred.stlouisfed.org/legal/ . |
| Nanya 2408; TAIEX; supplementary AAPL, MU, NVDA, NASDAQ | FinMind | https://finmind.github.io/en/ ; subject to current plan, privacy policy and disclaimer: https://finmind.github.io/en/Pricing/ , https://finmind.github.io/en/PrivacyPolicy/ , https://finmind.github.io/en/Disclaimer/ . Noncommercial academic acquisition was the intended route as of Dec 31 2026; raw redistribution is not allowed. Dataset names, query bounds, fields and reference digests are in manifests/finmind_reference.json. US field Close (not Adj_Close) and Taiwan field close. |
| Independent Taiwan point checks | TWSE | https://www.twse.com.tw/en/trading/historical/stock-day.html ; https://www.twse.com.tw/zh/trading/historical/fmtqik.html ; official manual check only; terms https://www.twse.com.tw/en/terms/use.html restrict automated acquisition absent required consent. |
| Branded DRAM revenue shares | TrendForce | https://www.trendforce.com/presscenter/news/20260907-13219.html ; obtain authorized quarterly rounded share figures for Q1/Q2; do not reproduce source figure or dataset without permission. |

## Normalized input layout

V5 prices.csv header: ticker,date,market,currency,provider,field,price_basis,close.
Portable analyzer only requires ticker,date,close. Local ISO date, positive
finite decimal, one row per ticker/date, no locale commas, no forward filling.
Use exact symbols above (Korean names mapped to SAMSUNG, SKHYNIX), keep all
observed local exchange sessions 2026-06-08–2026-12-24, except CXMT starts
2026-07-27. Match each stock to its local index; 1,351 V5 observations expected,
see series manifest for expected counts. Check source-specific adjustment policy
and actions before interpreting. Record source URLs, access date, extraction
method and transformed file SHA256. Supplemental data cover Nov 2025 to
2026-12-30; do not silently splice US supplementary prices into V5. Use exact
original source for exact comparison; an independently downloaded later file may
differ in metadata, row order or revised prices and is a distinct replication,
not the original archived input.

## Public issuer and regulatory information
- CXMT prospectus: https://static.cninfo.com.cn/finalpage/2026-07-22/1225435990.PDF
- Listing: https://www.sse.com.cn/disclosure/announcement/listing/ipo/c/c_20260724_10826610.shtml
- Final issuing proceeds: https://static.cninfo.com.cn/finalpage/2026-08-27/1225514122.PDF
- Additional investment: https://static.cninfo.com.cn/finalpage/2026-09-29/1225586329.PDF
- STAR50 revision: https://www.sse.com.cn/market/sseindex/diclosure/c/c_20261127_10839235.shtml
- KCMI alternative comparison and market volatility: https://www.kcmi.re.kr/en/report/report_view?report_no=2315
- Nanya IR: https://www.nanya.com/en/IR/16/Press%20Release?IRId=13157 and https://www.nanya.com/en/IR/16/Press%20Release?IRId=13160
- Korean KRX circuit-breaker dates: July 7, 13, 28, 29 and October 15, November 6 2026.
  KRX official notice collection https://kind.krx.co.kr/ ; first four dates
  only enter sensitivity exclusion. Governance script contains public SEC,
  corporate and Congressional source links.

All source permission claims must be checked at the date of reuse. No rights
to the private V5 archive, the source prices, output charts or derivative
datasets are granted by distributing code.
