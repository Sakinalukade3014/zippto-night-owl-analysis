-- Zippto Night Owl Round 2 | SQLite SQL
-- Tables:
-- clean_delivered_orders: one row per non-test delivered order, timestamps normalized to IST.
-- clean_refunds: refund transactions linked to the original delivered order; refund_amt is positive.
-- stores: store_id, city, night_enabled.
-- experiment_assignment: customer_id, experiment_group.
-- costs: see README for cost assumptions. Replace :launch_date with '2026-09-28'.

-- Q1. Cleaned delivered orders, all 16 weeks
SELECT COUNT(*) AS cleaned_delivered_orders
FROM clean_delivered_orders;

-- Q2. Net GMV by city since launch (GMV less linked refunds), ranked
WITH g AS (
  SELECT city, SUM(gmv) AS gmv
  FROM clean_delivered_orders
  WHERE order_ts_ist >= '2026-09-28 00:00:00'
  GROUP BY city
), r AS (
  SELECT city, SUM(refund_amt) AS refunded_gmv
  FROM clean_refunds
  WHERE order_ts_ist >= '2026-09-28 00:00:00'
  GROUP BY city
)
SELECT g.city, g.gmv, COALESCE(r.refunded_gmv,0) AS refunded_gmv,
       g.gmv-COALESCE(r.refunded_gmv,0) AS net_gmv
FROM g LEFT JOIN r USING(city)
ORDER BY net_gmv DESC;

-- Q3. Night order share since launch
SELECT 100.0*SUM(CASE WHEN period='night' THEN 1 ELSE 0 END)/COUNT(*) AS night_order_share_pct
FROM clean_delivered_orders
WHERE order_ts_ist >= '2026-09-28 00:00:00';

-- Q4. Average GMV by night/day since launch
SELECT period, AVG(gmv) AS average_order_value, COUNT(*) AS orders
FROM clean_delivered_orders
WHERE order_ts_ist >= '2026-09-28 00:00:00'
GROUP BY period;

-- Q5. On-time percentage by night/day since launch
SELECT period,
       100.0*AVG(CASE WHEN delivered_minutes <= promised_minutes THEN 1.0 ELSE 0.0 END) AS on_time_pct
FROM clean_delivered_orders
WHERE order_ts_ist >= '2026-09-28 00:00:00'
GROUP BY period;

-- Q6. Contribution margin per order by period.
-- Net revenue = 22% * (GMV - discount) + delivery fee.
-- Night store cost is charged for every night-enabled store-night, including zero-order nights.
WITH date_span AS (
  SELECT CAST(julianday(MAX(order_date))-julianday(MIN(order_date))+1 AS INTEGER) AS observed_dates
  FROM clean_delivered_orders
  WHERE order_ts_ist >= '2026-09-28 00:00:00'
), enabled_stores AS (
  SELECT COUNT(*) AS n FROM stores WHERE night_enabled=1
), totals AS (
  SELECT period, COUNT(*) AS orders,
         SUM(0.22*(gmv-discount)+delivery_fee-rider_cost-7.0) AS variable_contribution
  FROM clean_delivered_orders
  WHERE order_ts_ist >= '2026-09-28 00:00:00'
  GROUP BY period
)
SELECT period, orders,
       (variable_contribution -
        CASE WHEN period='night'
             THEN (SELECT n FROM enabled_stores)*(SELECT observed_dates FROM date_span)*2300.0
             ELSE 0 END) / orders AS contribution_margin_per_order
FROM totals;

-- Q7. City with most negative contribution margin per night order.
-- Four enabled stores per city; charge all calendar nights in the launch observation window.
WITH night_orders AS (
  SELECT city, COUNT(*) AS orders,
         SUM(0.22*(gmv-discount)+delivery_fee-rider_cost-7.0) AS variable_contribution
  FROM clean_delivered_orders
  WHERE order_ts_ist >= '2026-09-28 00:00:00' AND period='night'
  GROUP BY city
), nights AS (
  SELECT CAST(julianday(MAX(order_date))-julianday(MIN(order_date))+1 AS INTEGER) AS n
  FROM clean_delivered_orders
  WHERE order_ts_ist >= '2026-09-28 00:00:00'
), store_counts AS (
  SELECT city, COUNT(*) AS enabled_stores
  FROM stores WHERE night_enabled=1 GROUP BY city
)
SELECT n.city, n.orders,
       (n.variable_contribution - s.enabled_stores*t.n*2300.0)/n.orders AS contribution_per_night_order
FROM night_orders n
JOIN store_counts s USING(city)
CROSS JOIN nights t
ORDER BY contribution_per_night_order ASC
LIMIT 1;

-- Q8. Night repeat rate among customers with at least one night order since launch
WITH per_customer AS (
  SELECT customer_id, COUNT(*) AS night_orders
  FROM clean_delivered_orders
  WHERE order_ts_ist >= '2026-09-28 00:00:00' AND period='night'
  GROUP BY customer_id
)
SELECT COUNT(*) AS night_customers,
       SUM(CASE WHEN night_orders>=2 THEN 1 ELSE 0 END) AS repeat_customers,
       100.0*SUM(CASE WHEN night_orders>=2 THEN 1 ELSE 0 END)/COUNT(*) AS night_repeat_rate_pct
FROM per_customer;

-- Q9. Refund rate by original order period since launch
WITH g AS (
  SELECT period, SUM(gmv) AS gmv
  FROM clean_delivered_orders
  WHERE order_ts_ist >= '2026-09-28 00:00:00'
  GROUP BY period
), r AS (
  SELECT period, SUM(refund_amt) AS refunded_gmv
  FROM clean_refunds
  WHERE order_ts_ist >= '2026-09-28 00:00:00'
  GROUP BY period
)
SELECT g.period, COALESCE(r.refunded_gmv,0) AS refunded_gmv, g.gmv,
       100.0*COALESCE(r.refunded_gmv,0)/g.gmv AS refund_rate_pct
FROM g LEFT JOIN r USING(period);

-- Q10. Duplicate order rows removed from raw data
-- Run against raw_orders before deduplication:
SELECT COUNT(*)-COUNT(DISTINCT order_id) AS duplicate_order_rows_removed
FROM raw_orders;

-- Q11. Raw rows whose timestamps were explicitly stamped UTC (trailing Z)
SELECT COUNT(*) AS raw_utc_timestamp_rows
FROM raw_orders
WHERE created_at LIKE '%Z';

-- Q12. Night orders per assigned user and percentage lift
WITH night_counts AS (
  SELECT a.experiment_group, COUNT(o.order_id) AS night_orders,
         COUNT(DISTINCT a.customer_id) AS assigned_users
  FROM experiment_assignment a
  LEFT JOIN clean_delivered_orders o
    ON o.customer_id=a.customer_id
   AND o.order_ts_ist >= '2026-09-28 00:00:00'
   AND o.period='night'
  GROUP BY a.experiment_group
), rates AS (
  SELECT *, 1.0*night_orders/assigned_users AS night_orders_per_user
  FROM night_counts
)
SELECT experiment_group, night_orders, assigned_users, night_orders_per_user,
       100.0*((SELECT night_orders_per_user FROM rates WHERE experiment_group='free_delivery') /
              (SELECT night_orders_per_user FROM rates WHERE experiment_group='control') - 1) AS lift_vs_control_pct
FROM rates;
