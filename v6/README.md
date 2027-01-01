# CXMT V6 computational replication materials

**Authorized-source update, 2 January 2027:** The release uses Eulerpool’s approved academic research access and Korean official-source CSVs. Start with [AUTHORIZED_SOURCES.md](AUTHORIZED_SOURCES.md) for current acquisition, source attribution and replication. The historical material below remains for earlier-version provenance.

[Financial Data provided by Eulerpool Research Systems](https://eulerpool.com).

**Version 6 code and reproducibility documentation, with synthetic tests.** No market-close observations, derived market charts or result datasets are included. Raw market datasets remain restricted; derived publication materials use the separately documented academic authorization. This archive is distinct from the full working-paper manuscript. The earlier archived paper remains at DOI 10.5281/zenodo.21847934
and SSRN DOI 10.2139/ssrn.7250200.

## 1. Environment and smoke test

Python 3.12.16 is the recorded environment. The portable analyzer needs only
Python's standard library. Optional archived plotting/check scripts require
the package versions in requirements.txt; install these where authorized.
Run from this directory:

    python -B tests/test_replication.py

The test generates **invented** prices in temporary storage, runs the analyzer
twice, checks identical fingerprints, expected rows, an endpoint calculation,
window origin, duplicate rejection and no-overwrite protection. It is not a
test of real data. No provider network calls are made by this test.

## 2. Obtain and preprocess lawful input

Read SOURCES.md and manifests/v5_series_reference.json first. Obtain independent
authorized historical closes for V5 or use an already-authorized exact copy
of the frozen CSV. Save privately outside any public repository. Verify data
rights and preserve original snapshots with their own hashes. Do not fetch
restricted data automatically. The historical authorized FinMind academic API
query is recorded in manifests/finmind_reference.json. If current provider
terms still allow the specific request, execute the optional original fetcher
with an empty new destination; otherwise acquire independently through a
permitted route. Never publish its responses or credential values.

    python -B frozen/fetch_finmind_candidate.py /private/new_finmind

If you hold a legitimate normalized V5 CSV and authorized FinMind JSON panel,
run:

    python -B src/normalize_finmind.py --v5 /private/prices.csv --finmind /private/new_finmind --out /private/normalized

This verifies each FinMind file's recorded checksum and keeps the separate
early series. It combines only 2408/TAIEX 2026-06-08 through 2026-12-24 with the
V5 series; US supplementary data are not substituted. The portable main file
has 12 symbols; the early file has six. For actual V5 exact-match validation,
compare the checksum in manifests/frozen_input_hashes.txt. A new provider
response may differ at byte level; recorded file hashes are fingerprints,
not guarantees that a later query returns identical data.

## 3. Calculate and independently reproduce

    python -B src/replicate.py --prices /private/normalized/main.csv --early-prices /private/normalized/early.csv --out /private/new_results

The analyzer computes local close-to-close price returns, stock-minus-index
differences, initial and final fixed-window volatility, rolling comparison,
common-date group means/counts/ranges, issuer post-close path, STAR50
inclusion segments and Korea circuit-breaker sensitivity. All result files
remain private unless permission allows redistribution.
The initial incumbent window is anchored at 24 July close, includes 27 July
as the first return, and uses 20 local return intervals. The issuer's
aftermarket baseline is the 27 July first close; t+20 means 20 later intervals.
The terminal date is 24 December. The earlier 120-return history ends 26 May.
No missing data imputation, foreign-currency conversion or cash-dividend
reinvestment. The subtraction is descriptive, not a fitted-market abnormal
return, statistical test, proof of spillover or causal identification.

On a new independently acquired series, compare results with the publication
only if rights permit and record source differences. Do not weaken assertions
or overwrite input snapshots to force matching results.

## 4. Frozen calculation copies for exact-input audit

The frozen/ directory preserves the historic analysis logic alongside the
portable entry point. Original paths are placeholders, not hidden resources.
Where the original hard-coded observed closes, expected result arrays or
licensed share values, those values were removed; otherwise code files were
copied exactly. These public-candidate variants cannot perform the omitted
value-literal checks, but exact input SHA checks remain. In particular,
frozen/check_a2_a3.py and frozen/render_results.py retain data validation but
no embedded output arrays. frozen/market_share.py requires a separate
authorized CSV (company,2026q1_share_pct,2026q2_share_pct). Neither raw input nor
images nor calculations produced by scripts are shipped here. The frozen
versions use the recorded exact V5 and FinMind input hashes, while the
portable entry point permits fresh independently acquired data. The historic
finmind extension is a supplementary panel; its later December 30 endpoint
is only a sensitivity, not a replacement for December 24.

For exact frozen copies, use the original V5 ZIP and matching input paths
**only if held under appropriate permission**:

    python -B frozen/three_phase.py /private/V5_PRIVATE.zip /private/new_phase.csv
    python -B frozen/rolling_baseline.py /private/V5_PRIVATE.zip /private/new_rolling.csv
    python -B frozen/compare_governance.py /private/V5_PRIVATE.zip /private/new_events.csv
    python -B frozen/b05_compare.py --prices /private/run1/prices.csv --out /private/new_b05
    python -B frozen/analyze_finmind_candidate.py /private/finmind /private/new_finmind_results /private/run1/prices.csv

The old check and figure scripts run with a user-created private work root
containing the matching directory structure:
- cxmt_v5_offline/run1/prices.csv
- cxmt_v5_offline/run1/daily_price_returns.csv
- cxmt_finmind_candidate/private_inputs/extended/manifest.json plus six authorized series
- cxmt_rolling_baseline/rolling.csv
- cxmt_finmind_candidate/run1/window_results.csv
- an empty cxmt_v6_author_a23_audit directory.

From that work root, use /path/to/package/frozen in place of FROZEN:

    python -B FROZEN/check_a2_a3.py
    python -B FROZEN/check_krx_circuit_breakers.py
    python -B FROZEN/check_common_date_windows.py . /private/new_common
    python -B FROZEN/render_results.py --root . --out /private/new_figures
    python -B FROZEN/nanya_publication_layout.py /private/finmind /private/new_nanya_figure
    python -B FROZEN/network_publication_layout.py /private/new_network_figure
    python -B FROZEN/market_share.py /private/new_share_figure --shares /private/authorized_shares.csv

Some frozen scripts enforce strict row counts and input checksums, and do not
accept a later API snapshot with different bytes. Do not alter checks to pass.
All new output destinations should be freshly created outside any public
repository and remain local. The original source data and entire raw/derived
archives are deliberately excluded.

## 5. Integrity and limitations

SHA256SUMS.txt fingerprints the code, tests and metadata in this package.
Reference hashes listed separately describe data files *not supplied*. Check
both when relevant. The local synthetic test validates the portable
comparison logic, not all original acquisition scripts, figure renderers,
data rights or final paper. In an external replication, acquisition,
cleaning, corporate actions, source permission and matching observations
remain the researcher's responsibility. Report data revisions rather than
silently substituting them.

OpenAI ChatGPT assisted preparing calculation code, source search, data
processing, independent validation and reproducibility documentation.
The human author retains responsibility for research interpretation and
final verification. The existing repository MIT license applies to the original software and documentation in this package; it does not extend to third-party data, provider content, or the manuscript.

### Candidate verification log

The portable normalizer and analyzer were also executed against the author's
lawfully held, hash-matching V5 and FinMind inputs in an isolated temporary
directory. The primary 12-series normalization contained 1,625 records and
the six-series earlier panel contained 1,728 records. The incumbent initial
volatility and terminal group summaries were compared with the frozen
research records and agreed at reported precision. This was an offline
calculation check, not a new provider-collection or licensing check.
All real-data intermediate outputs were kept outside this candidate and were
removed with the temporary test directory. No numerical outcome tables are
included here.
