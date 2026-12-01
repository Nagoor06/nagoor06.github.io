# RetailPulse | E-commerce Operations Analytics

**Project implemented: December 2026** • Python / SQL / Excel reporting / responsive web dashboard

This project analyzes a **real, anonymized, historical** public dataset: [Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) on Kaggle. It covers approximately 100k Brazilian marketplace orders from 2016–2018. No fabricated 2026 transactions or production KPI claims.

## Why it matters

A practical operational scorecard for business teams investigating cancellations, late deliveries, purchase trends, and regional issues. Includes explicit KPI definitions, reproducible transformations, SQLite fact table, SQL RCA questions, and a responsive interactive visualization.

## Rebuild from original Kaggle files

1. Download the original CSV archive from [Kaggle](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce). A free Kaggle account may be needed.
2. Extract these four original filenames into `data/raw/`: `olist_orders_dataset.csv`, `olist_order_items_dataset.csv`, `olist_customers_dataset.csv`, `olist_order_reviews_dataset.csv`.
3. Run `python scripts/build.py` with Python 3.10+. It uses only Python's standard library.
4. Run `python -m http.server 8000 --directory web` and visit `http://localhost:8000`.
5. Run `python -m unittest discover -s tests -v` for fixture-based transformation tests.

The build creates `web/summary.json` for a deployable, pre-aggregated dashboard and `data/processed/olist_analytics.sqlite` for reproducible SQL exploration. **No private Kaggle API token is required.** The raw dataset is not redistributed in this repository.

## SQL/RCA

`sqlite3 data/processed/olist_analytics.sqlite < sql/analysis.sql`

The dashboard compares **absolute delay volumes** (where to focus operational resources) with **delay rates** (how severely a population is affected). Explore state / purchase month filters. The principal RCA hypotheses for delivery delays—route, freight, order mix, seller location—require additional controls; the dashboard does not claim causality.

## Important analytical decisions

- **Grain:** One row per unique, valid order; order-item values aggregate to order level to avoid payment/order-item join duplication.
- **Revenue proxy:** Sum of product prices plus freight. This is a *gross order value proxy*, not recognized revenue or cash settled.
- **Late delivery:** Order has an actual delivery date later than the estimated delivery date. Denominator: delivered orders with an estimated date. Canceled and still-shipping orders are not counted as on-time.
- **Reviews:** Reviews are collapsed per order before joining to avoid duplicated orders.
- **Cancellations:** `order_status = canceled` divided by all valid orders.
- **Calendar:** Month of purchase, *not* delivery month. Aggregates represent historical 2016–2018 data.
- **Data quality:** Tracks duplicate order IDs, malformed purchase dates, orphan order-item rows, and review coverage.

## Live demo and GitHub Pages deployment

**Official dashboard:** https://nagoor06.github.io/retailpulse/

**Source:** https://github.com/Nagoor06/nagoor06.github.io/tree/main/retailpulse

Published directly through GitHub Pages on the user's `nagoor06.github.io` repository with `.github/workflows/pages.yml`. The static dashboard files (`index.html`, `styles.css`, `app.js`, `summary.json`) are under `retailpulse/`. The live URL and month/state filters were verified through a public browser on December 1, 2026. This project does not use RawGitHack.

To run locally, serve `web/` with `python -m http.server 8000 -d web` and open http://localhost:8000. For an offline version, run `python scripts/make_offline.py` and open `web/offline-demo.html`. Both use grouped aggregates, not raw individual customer records.

The dashboard supports month/state filters, weighted delivery-rate and cancellation-rate calculations, interactive charts, state rankings by delay volume or rate, dynamic anomaly comparisons with adjacent months, CSV exports, and a responsive layout. Missing-denominator rates display as N/A rather than 0%.

## Dataset attribution

Olist, *Brazilian E-Commerce Public Dataset by Olist*, via Kaggle: https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce. Verify the dataset's current license/attribution terms before redistributing full raw files. Original dataset owner retains their rights. This project independently writes analytics code and dashboard interface.

## Excel stakeholder report

After the original Kaggle data is processed, run `python scripts/export_excel.py`. This creates `RetailPulse_Olist_Excel_Report.xlsx` with KPI definitions, a monthly performance table/chart, and state-level RCA. The workbook is generated from the **same computed aggregates** as the web dashboard; no independent manual numbers are introduced. This is reporting automation, not a claim of advanced manual Excel expertise.

### Automatic Kaggle retrieval / deploy build

Run `pip install kagglehub` followed by `python scripts/fetch_kaggle.py` to download the original public dataset via KaggleHub. Some Kaggle environments may require an authenticated Kaggle account or secrets; never commit credentials. Then run `python scripts/build.py`. The included `render.yaml` describes a static deploy that runs both steps at build time. **Deployment itself is not confirmed until the host reports a successful build and serves the generated dashboard.**

## Verified results (December 1, 2026)

- 99,441 unique orders; 625 canceled (0.63%).
- 7,827 late deliveries among 96,476 eligible delivered orders (8.11%).
- R$15,843,553.24 product-plus-freight order value proxy (not net revenue).
- 98,673 reviewed orders; the web dashboard calculates reviewed-order-weighted average ratings.
- March 2018: 1,496 late deliveries / 7,003 eligible delivered orders (21.36%). Rio de Janeiro within the same cohort: 319 / 864 (36.92%).

These figures come from the original nine Kaggle CSVs supplied for this analysis. The public website publishes only grouped historical aggregates; raw customer-level CSVs are omitted. Results are descriptive and do not establish the cause of delivery delays.

### Source verification

Run `python scripts/build.py` to regenerate the published aggregates and SQLite fact table from original CSVs; then run `python scripts/verify_summary.py`, `python -m unittest discover -s tests -v`, and `python scripts/export_excel.py` for the Excel stakeholder workbook. The JavaScript syntax can be checked with `node --check web/app.js`. The GitHub Pages workflow validates the 99,441-order total before deployment.