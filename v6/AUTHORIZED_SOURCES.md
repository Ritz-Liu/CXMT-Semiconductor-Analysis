# Data provenance and authorized replication — 2 January 2027

[Financial Data provided by Eulerpool Research Systems](https://eulerpool.com).

The author's academic Research Account was approved and activated on 2 January
2027 (China Standard Time). Its Startup-equivalent academic access affords
1,000,000 monthly API requests without charge until 1 April 2027. The [academic
access page](https://eulerpool.com/financial-data-api/use-cases/academic-research)
and [licensing terms](https://eulerpool.com/financial-data-api/licensing) permit
academic publication and publication of derived analytics under the authorized
plan; bulk market prices remain restricted. No key, credentials, raw quotation
data or daily result series is distributed here. The code license does not
extend to market data or third-party content. The API account and its expiry
are specific to the author; other researchers may apply independently via the
provider's support procedure.

## Retrieval and preparation

1. Acquire access to Eulerpool appropriate for your research. Use
   `python src/fetch_eulerpool.py --authorization-confirmed --out /private/eulerpool`;
   provide your key interactively or through your own private environment.
   Never commit it. The endpoints, identifiers, date bounds, field definitions
   and validation are recorded in the script. The retrieval script uses
   documented REST endpoints; the author accessed and verified these through
   the official authenticated API console. No web scraping is involved.
2. Download the public-source Korean daily CSVs manually: [Samsung](https://cashlogy.kr/stock-data/005930.csv),
   [SK hynix](https://cashlogy.kr/stock-data/000660.csv), and [KOSPI](https://cashlogy.kr/kospi.csv).
   Store the three files in a private directory. Cashlogy mirrors official
   [FSC stock-price data](https://www.data.go.kr/data/15094808/openapi.do)
   and Bank of Korea ECOS index data. Attribute the original provider and
   [Cashlogy](https://cashlogy.kr/); [CSV use terms](https://cashlogy.kr/terms).
3. Prepare the analysis inputs without imputation:
   `python src/prepare_authorized.py --eulerpool /private/eulerpool/prices.csv --korea /private/korea --out /private/prepared`
4. Run `python src/replicate.py --prices /private/prepared/main_private.csv --early-prices /private/prepared/extended_private.csv --out /private/results`.
   This produces the 1,625 main and 1,728 long-panel input counts and the
   tables' calculations; run twice with fresh output directories and compare
   fingerprints. If a provider revises history, preserve the independent
   acquisition and document the difference.
5. Run `python src/render_authorized.py --root /private/results --out /private/results_figures`
   and `python src/render_nanya.py /private/prepared/extended_private.csv /private/nanya_figure`.
   The figures use derived returns, endpoint differences and standard
   deviations. Add the mandatory linked attribution to public documents'
   footer and data provenance/imprint. Do not distribute the private daily
   analysis CSVs or API responses without additional permission.

Historical V5/FinMind source routes remain in SOURCES.md for version provenance.
They were not silently overwritten. The re-acquisition was compared against
the old archives at two decimal places; all reported table values and counts
passed an independent 122-value/count audit, including the four research
questions. Tiny quote-provider differences were documented in the private
audit rather than treated as material findings.

[Financial Data provided by Eulerpool Research Systems](https://eulerpool.com).
