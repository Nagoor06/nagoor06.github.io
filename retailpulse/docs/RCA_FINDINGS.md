# Delivery delay RCA — March 2018 Olist purchase cohort

**Source:** Olist Brazilian E-Commerce Public Dataset on Kaggle.
**Analysis prepared:** 1 December 2026.
**Historical period:** 2016–2018. This does not describe current logistics performance.

## What changed
- **2018-03:** 1,496 of 7,003 delivered orders were late vs original estimated delivery (21.36%).
- Adjacent purchase cohorts: 2018-02 **16.00%**, 2018-04 **5.31%**. March vs April is **16.05 percentage points**.
- Overall benchmark: **8.11%** across 96,476 eligible historical deliveries.

## Where to investigate first

| Destination state | Late orders | Eligible deliveries | Late rate |
|---|---:|---:|---:|
| SP | 347 | 2,971 | 11.68% |
| RJ | 319 | 864 | 36.92% |
| MG | 199 | 856 | 23.25% |
| RS | 84 | 407 | 20.64% |
| BA | 83 | 235 | 35.32% |

**Volume versus rate:** São Paulo contributes the largest count of affected orders. Rio de Janeiro has a higher within-region late rate and should be investigated for severity. Neither measure alone establishes root cause.

## Hypotheses to test (not conclusions)

1. **Cross-state logistics:** compare seller/customer route pairs using `olist_sellers_dataset.csv` and `olist_order_items_dataset.csv`.
2. **Freight and basket effects:** compare freight per item, item counts, and category distribution across late and on-time cohorts.
3. **Promise-date changes:** assess whether ETA targets differ for cohorts and regions; delayed does not necessarily mean transit time deteriorated.
4. **Customer impact:** compare review scores for delayed vs on-time delivered orders; check review missingness.
5. **Data completeness:** exclude partially observed tail cohorts from trend narratives; confirm date parsing and status transitions.

## Method and limitations

- One row per order; line items are aggregated before joining to avoid duplication.
- A late delivery requires an actual delivery timestamp later than the estimated date, among delivered orders with ETA.
- Groups use **purchase month**, not month of shipment/delivery.
- The result is descriptive association, **not causal proof**. Carrier identifiers and complete shipment milestone timestamps are unavailable.
- All values generated from the user-supplied original Olist CSV archive.
- Source: https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce

## Reproduce

```bash
python scripts/build.py
python scripts/verify_build.py
python -m unittest discover -s tests -v
```