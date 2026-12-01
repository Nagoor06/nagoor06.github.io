-- Run with: sqlite3 data/processed/olist_analytics.sqlite < sql/analysis.sql
-- Grain: one row per valid order. Late delivery rates only count delivered orders.
-- Monthly operational scorecard
SELECT order_month, COUNT(*) AS orders,
 ROUND(SUM(product_value_brl + freight_brl),2) AS gmv_proxy_brl,
 ROUND(100.0*SUM(status='canceled')/COUNT(*),2) AS cancel_rate_pct,
 ROUND(100.0*SUM(late)/NULLIF(SUM(delivered),0),2) AS late_delivery_rate_pct
FROM order_fact GROUP BY order_month ORDER BY order_month;
-- Root-cause shortlist: high late delivery rates, minimum 100 delivered orders
WITH state_delivery AS (
 SELECT state, COUNT(*) AS orders, SUM(delivered) AS delivered, SUM(late) AS late,
 ROUND(100.0*SUM(late)/NULLIF(SUM(delivered),0),2) AS late_pct
 FROM order_fact GROUP BY state
) SELECT * FROM state_delivery WHERE delivered>=100 ORDER BY late_pct DESC;
-- Find states contributing MOST late deliveries, not just worst rates
SELECT state, SUM(late) AS late_deliveries,
 ROUND(100.0*SUM(late)/NULLIF((SELECT SUM(late) FROM order_fact),0),2) AS share_of_late_pct
FROM order_fact GROUP BY state ORDER BY late_deliveries DESC LIMIT 10;
-- Example issue investigation by month and state
SELECT order_month,state,COUNT(*) AS orders,SUM(late) AS late,
 ROUND(100.0*SUM(late)/NULLIF(SUM(delivered),0),2) AS late_pct
FROM order_fact GROUP BY order_month,state HAVING SUM(delivered)>=30 ORDER BY late_pct DESC LIMIT 20;
