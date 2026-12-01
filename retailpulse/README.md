# RetailPulse | E-commerce Operations Analytics

**Project start: December 2026** • Python / SQL / Excel reporting / responsive web dashboard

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

## Deployment

Publish the `web/` directory to any static hosting provider **after running the build** (which generates `summary.json` from real Kaggle data). For Render Static Site use `publishPath=web` and include generated `summary.json` in the repo, or set up a build command that downloads the Kaggle files in a secure environment. Do not publish a blank/demo page as a live data demo.

## Dataset attribution

Olist, *Brazilian E-Commerce Public Dataset by Olist*, via Kaggle: https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce. Verify the dataset's current license/attribution terms before redistributing full raw files. Original dataset owner retains their rights. This project independently writes analytics code and dashboard interface.

## Excel stakeholder report

After the original Kaggle data is processed, run `python scripts/export_excel.py`. This creates `RetailPulse_Olist_Excel_Report.xlsx` with KPI definitions, a monthly performance table/chart, and state-level RCA. The workbook is generated from the **same computed aggregates** as the web dashboard; no independent manual numbers are introduced. This is reporting automation, not a claim of advanced manual Excel expertise.

### Automatic Kaggle retrieval / deploy build

Run `pip install kagglehub` followed by `python scripts/fetch_kaggle.py` to download the original public dataset via KaggleHub. Some Kaggle environments may require an authenticated Kaggle account or secrets; never commit credentials. Then run `python scripts/build.py`. The included `render.yaml` describes a static deploy that runs both steps at build time. **Deployment itself is not confirmed until the host reports a successful build and serves the generated dashboard.**

## Verified public preview (1 Dec 2026)

**Interactive dashboard:** https://raw.githack.com/Nagoor06/nagoor06.github.io/main/retailpulse/index.html

The dashboard HTML was published as a new path in the existing public `Nagoor06/nagoor06.github.io` repository. The RawGitHack-hosted preview was independently opened and confirmed to show 99,441 orders, the charts, regional filters and March 2018 RCA. This is a public CDN preview, **not a verified deployment through GitHub Pages or Render**. GitHub Pages on that repository returned 404 when checked, so don't use the shorter `nagoor06.github.io/retailpulse/` URL yet.

To run offline, open `web/offline-demo.html` in a browser; it embeds only grouped historical aggregates. For a custom-domain production deployment, activate GitHub Pages or confirm your Render workspace and deploy the `web` directory with a static build.

**Verified dataset figures:** 99,441 unique orders, 7,827 late deliveries among 96,476 ETA-eligible delivered orders (8.11%), 625 canceled orders, and R$15,843,553.24 gross product-plus-freight order-value proxy. The March 2018 cohort had 1,496 late deliveries among 7,003 delivered orders (21.36%). These figures are derived from the user's original nine Kaggle CSVs, not estimates or live business KPIs.

Run `python scripts/verify_build.py` after `python scripts/build.py` to reconcile source totals. The workbook is generated with `python scripts/export_excel.py` (requires `artifact_tool`).