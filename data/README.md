# Data

This project runs against the **Maven Analytics CRM Sales Opportunities** dataset — a public CRM dataset published by Maven Analytics for educational and portfolio use.

## What's in it

8,800 sales opportunities across 5 tables:

| File | Rows | Purpose |
|---|---|---|
| `accounts.csv` | 85 | Customer accounts (sector, revenue, employees, location) |
| `products.csv` | 7 | Product catalog (series, suggested price) |
| `sales_teams.csv` | 35 | Sales agents and their managers |
| `sales_pipeline.csv` | 8,800 | The deal pipeline — stage, dates, close value |
| `metadata.csv` | — | Data dictionary |

Time range: deals span 2016–2017. The lead scorer anchors `ref_date = max(close_date)` from the data (not wall-clock time), so the system stays meaningful regardless of when you run it.

## Get the data

```bash
python3 scripts/fetch_data.py
```

This downloads the CSVs from the source and drops them in `src/data/`. CSVs are not committed to this repo — they're fetched at install time.

If automatic fetch fails (Maven URL changed, you're offline, etc.), you can download manually from:

- Maven Analytics — https://mavenanalytics.io/data-playground (search for "CRM Sales Opportunities")
- Kaggle mirrors of the same dataset are also commonly available

Drop the 5 CSVs into `src/data/` and you're set.

## Attribution

This dataset is published by **Maven Analytics** for educational and portfolio use. Their data-playground license permits portfolio projects with attribution. This repo does not redistribute the CSV files themselves — only the code that operates on them. Cite Maven Analytics if you reuse data sourced via this project.
