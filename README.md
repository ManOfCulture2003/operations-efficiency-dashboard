# Operations Efficiency Dashboard

A **free, local-first operations analytics report** that converts daily machine totals into defensible KPIs, CSV exports, charts and an offline HTML dashboard. It runs on Windows, macOS or Linux with Python. This is a portfolio demonstration, **not a record of actual employer operations**.

## What it does

- Generates reproducible **clearly labeled synthetic** daily records with `--seed` (default), or analyzes your **own authorized CSV** using `--input`.
- Validates dates, numeric values, machine identifiers, uniqueness and internal consistency before calculating anything.
- Computes machine and daily summaries using **weighted rates**, avoiding the mistake of averaging percentages with different denominators.
- Distinguishes **delay incidence** (% of operations delayed) from **delay duration** (minutes per operation). These are not interchangeable.
- Filters an inclusive date range and saves an offline `report.html`, four CSVs and two PNG charts.
- Uses local files only; it does not upload your data or require an account.

## Quick start

```bash
git clone https://github.com/ManOfCulture2003/operations-efficiency-dashboard.git
cd operations-efficiency-dashboard
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
python -m pip install -r requirements.txt
python operations_efficiency_dashboard.py --seed 42 --days 90
```

Open `reports/report.html` in your browser. The default sample begins on **2026-01-01** and uses fictional machines. Output is ignored by Git; do not commit private business data.

### Analyze your own CSV

```bash
python operations_efficiency_dashboard.py --input my_operations.csv --start 2026-02-01 --end 2026-02-28 --output-dir my_report
```

Required columns (one record per date and machine):

| Date | Machine | Operations | DelayedOperations | DelayMinutes |
|---|---|---:|---:|---:|
| 2026-02-01 | Machine_A | 100 | 8 | 35 |
| 2026-02-01 | Machine_B | 120 | 0 | 0 |

- `Date`: valid ISO `YYYY-MM-DD` calendar date; duplicate Date/Machine pairs are rejected.
- `Machine`: 1–40 ASCII letters, digits, `_` or `-`, starting with a letter or digit (also prevents spreadsheet formula injection in exports).
- `Operations`: positive whole number.
- `DelayedOperations`: whole number between 0 and `Operations`.
- `DelayMinutes`: nonnegative whole minutes; must be zero if `DelayedOperations` is zero.
- Limits: 100,000 records and 20 MiB per input CSV. Oversized files are rejected before parsing; no report is written. CSV contents are processed locally and not sent anywhere.
- Supply plain UTF-8 CSV (with or without a BOM), not compressed files. Header validation and parsing use the same bounded snapshot. Duplicate headers, malformed quoting, and rows with extra or missing cells are rejected. Blank lines and properly quoted commas are supported. Machine names such as `NA` and `NULL` stay literal names; empty required values still fail validation. The CSV parser also enforces its field-size safety limit.

### KPI definitions

| KPI | Calculation | Interpretation |
|---|---|---|
| Delay incidence (%) | `100 × sum(DelayedOperations) / sum(Operations)` | Share of operations that experienced a delay |
| Delay minutes per operation | `sum(DelayMinutes) / sum(Operations)` | Average delay burden per operation, including non-delayed operations |
| Minutes per delayed operation | `sum(DelayMinutes) / sum(DelayedOperations)` | Delay duration among delayed operations; blank if none were delayed |

The offline HTML report now displays overall KPIs across all selected machines. `MinutesPerDelayedOperation` is blank in the overall CSV (and shown as N/A in HTML) when no delays occurred, rather than implying a measured zero-minute delay.

All summaries use **total numerators and denominators**, not the unweighted average of daily ratios. Delays are synthetic in demo mode; no causal inference, productivity improvements, or accuracy claims are made.

## Output files

`reports/report.html` (offline dashboard), `records.csv` (validated selected rows), `machine_kpis.csv`, `daily_kpis.csv`, `overall_kpis.csv` (weighted totals across all selected machines), `delay_incidence.png`, `delay_minutes_per_operation.png`. Legacy `operations_delay_rate.png` in the repository predates this update and should not be treated as the new report output.

## Test

```bash
python -m pip install -r requirements-dev.txt
python -m pytest -q
```

GitHub Actions runs tests and generates a smoke-test report on Ubuntu and Windows with Python 3.11 and 3.13. Manual testing with your own Windows environment and real authorized business CSVs is still recommended.

## Architecture and limitations

`generate_data → validate_data → filter_dates → summarize → save charts/CSV/HTML`. The report is static; rerun the CLI to refresh it. The synthetic generator models three fictional machines with fixed delay probabilities for illustration only; it is not a calibrated simulation of any actual facility. Input data quality and the meaning of 'delayed operation' must be established by whoever collects real records. Output HTML references PNGs in the same directory, so keep the report files together. No database or network service is required.

## Interview explanation

"I built a local analytics workflow that validates operations CSVs, computes weighted delay KPIs, and generates an offline dashboard. I separated the frequency of delays from their duration, tested invalid input and weighted aggregation, and automated cross-platform testing. The default dataset is explicitly synthetic."

## License

MIT. The original repository README stated an MIT license, but the repository has no `LICENSE` file yet; verify license ownership before distributing third-party contributions.

The report checks now exercise sparse CSV input, calendar coverage, and chart replacement together. Coverage describes the days between the first and last selected records, not scheduled operating days. Each chart is replaced only after rendering succeeds. A failed report refresh can still leave some CSV files updated; the whole report folder is not a single transaction.

Calling validate_data directly with a DataFrame now rejects duplicate column names before processing values, matching the CSV import checks. Tests cover each required column and verify that rejected input is not modified.

Direct DataFrame input rejects complex values in all three count columns, including complex values with a zero imaginary part. Counts must be real whole numbers. Tests verify a clear error and that rejected input remains unchanged.

Use `--machine Machine_A` to report on one exact, case-sensitive machine identifier. It works with `--start` and `--end`, and applies to records, all KPI exports, charts, HTML, and coverage. Omit it to include all machines. Invalid or unmatched filters stop before output files are changed. Example: `python operations_efficiency_dashboard.py --input data.csv --machine Machine_A --start 2026-01-01 --output-dir reports-machine-a`.

The HTML report includes overall operations, delayed operations, delay minutes, and a weighted delay rate for the selected records. Totals respect date and machine filters. The rate is computed from summed counts, never by averaging machine percentages. For example, 10 delays among 100 operations plus 0 among 900 gives an overall 1%, not 5%.

CSV and HTML outputs are written to temporary files beside their destination and replaced only after the writer succeeds. Partial-write failures preserve the previous target and clean up the temporary file. This protects each file separately; a whole report refresh is not a transaction, so files completed earlier can already contain new data.

The export recovery tests also simulate a locked destination at the final replacement step for all four CSV files and the HTML report. They verify the previous target survives, temporary files are removed, and a subsequent report run succeeds after the lock is released.

Direct DataFrame imports reject date/time and duration values in count columns before numeric conversion. This prevents pandas from treating duration nanoseconds as operation counts. Tests cover all three count columns and confirm rejected input stays unchanged.

The overall KPI CSV and HTML table use the same date- and machine-filtered records. The overall CSV also uses temporary-file replacement, with tests for interrupted writes, locked destinations and successful retries. Coverage columns and input validation remain in place. HTML reconciliation tests select the machine table explicitly so the overall table cannot be mistaken for machine rows.

Each successful run now writes report_manifest.json last. It records the source type, synthetic generation settings, selected row count, filters and SHA-256 hashes of the seven other exports, without recording private source paths. Compare each exported file hash with the manifest to detect changed files or an incomplete refresh. A failed refresh can leave mixed old/new files; the previous manifest is retained until the new one is fully written. Hashes detect differences, not authenticity, and the folder is not a transaction. Tests cover filtered data, interrupted writes, locked-file retry and source-file protection.
