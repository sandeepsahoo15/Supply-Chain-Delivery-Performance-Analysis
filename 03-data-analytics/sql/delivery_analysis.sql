-- Delivery performance analysis in SQL (SQLite 3.25 or newer)
-- Data: cleaned Olist orders from Brazil, 2016 to 2018. Not Flipkart data.
--
-- Definitions
--   Late      = delivered on a calendar day after the estimated date (column is_late)
--   Late rate = late orders / deliveries with a delivery date (is_measurable_delivery = 1)
--   Median    = the middle value. SQLite has no simple MEDIAN, so we number the rows
--               from smallest to largest and average the middle one or two.
--
-- Each query starts with "-- name:" so that run_queries.py can save its result.

-- name: q1_orders_placed
-- Question 1: How many orders were placed?
SELECT COUNT(*) AS orders_placed
FROM orders;

-- name: q2_orders_delivered
-- Question 2: How many were delivered? See every status, not only "delivered".
SELECT order_status,
       COUNT(*) AS orders,
       ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM orders), 2) AS percent_of_orders
FROM orders
GROUP BY order_status
ORDER BY orders DESC;

-- name: q3_late_deliveries
-- Question 3: How many were delivered late?
-- The second on-time rate also counts orders that are overdue and were never delivered.
SELECT SUM(is_measurable_delivery) AS measurable_deliveries,
       SUM(is_late) AS late_deliveries,
       1.0 * SUM(is_late) / SUM(is_measurable_delivery) AS late_rate,
       SUM(is_overdue_undelivered) AS overdue_undelivered,
       1.0 * (SUM(is_measurable_delivery) - SUM(is_late))
           / (SUM(is_measurable_delivery) + SUM(is_overdue_undelivered)) AS on_time_rate_incl_overdue
FROM orders;

-- name: q3_check_late_rule
-- Check: rebuild the late count from the original dates. DATE() drops the time of day,
-- so an order that arrives on the promised day is not marked late.
SELECT COUNT(*) AS late_from_dates
FROM orders
WHERE is_measurable_delivery = 1
  AND DATE(delivered_at) > DATE(estimated_date);

-- name: q3_late_by_month
SELECT purchase_month,
       COUNT(*) AS deliveries,
       SUM(is_late) AS late,
       1.0 * SUM(is_late) / COUNT(*) AS late_rate
FROM orders
WHERE is_measurable_delivery = 1
  AND in_trend_window = 1
GROUP BY purchase_month
ORDER BY purchase_month;

-- name: q4_stage_durations
-- Question 4: How long did fulfilment and transportation take?
-- Step 1: put the stages under each other. Step 2: rank the days. Step 3: take the middle.
WITH stage_days AS (
    SELECT 'fulfilment' AS stage, is_late, fulfilment_days AS days FROM orders WHERE is_measurable_delivery = 1
    UNION ALL
    SELECT 'transport', is_late, transport_days FROM orders WHERE is_measurable_delivery = 1
    UNION ALL
    SELECT 'total', is_late, total_days FROM orders WHERE is_measurable_delivery = 1
),
grouped AS (
    SELECT stage, 'all orders' AS order_group, days FROM stage_days WHERE days IS NOT NULL
    UNION ALL
    SELECT stage, CASE is_late WHEN 1 THEN 'late' ELSE 'on time' END, days FROM stage_days WHERE days IS NOT NULL
),
ranked AS (
    SELECT stage, order_group, days,
           ROW_NUMBER() OVER (PARTITION BY stage, order_group ORDER BY days) AS row_num,
           COUNT(*) OVER (PARTITION BY stage, order_group) AS n
    FROM grouped
)
SELECT stage, order_group, MAX(n) AS orders_measured, AVG(days) AS median_days
FROM ranked
WHERE row_num IN ((n + 1) / 2, (n + 2) / 2)
GROUP BY stage, order_group
ORDER BY stage, order_group;

-- name: q5_late_by_category
-- Question 5: Which product categories experienced delays?
-- DISTINCT matters: without it, an order with three items would count three times.
WITH order_category AS (
    SELECT DISTINCT i.order_id, p.product_category
    FROM order_items AS i
    JOIN products AS p ON p.product_id = i.product_id
)
SELECT c.product_category,
       COUNT(*) AS deliveries,
       SUM(o.is_late) AS late,
       1.0 * SUM(o.is_late) / COUNT(*) AS late_rate
FROM order_category AS c
JOIN orders AS o ON o.order_id = c.order_id
WHERE o.is_measurable_delivery = 1
GROUP BY c.product_category
HAVING COUNT(*) >= 300              -- small groups can swing by chance
ORDER BY late_rate DESC;

-- name: q5_office_furniture_sellers
-- Office furniture is slow to hand over. Is it the category or one seller?
WITH office AS (
    SELECT DISTINCT i.order_id, i.seller_id, o.is_late, o.fulfilment_days
    FROM order_items AS i
    JOIN products AS p ON p.product_id = i.product_id
    JOIN orders AS o ON o.order_id = i.order_id
    WHERE p.product_category = 'office_furniture'
      AND o.is_measurable_delivery = 1
)
SELECT seller_id,
       COUNT(*) AS deliveries,
       SUM(is_late) AS late,
       ROUND(AVG(fulfilment_days), 1) AS average_fulfilment_days
FROM office
GROUP BY seller_id
ORDER BY deliveries DESC
LIMIT 5;

-- name: q6_late_by_state
-- Question 6: Which regions had poor delivery performance?
SELECT customer_state,
       COUNT(*) AS deliveries,
       SUM(is_late) AS late,
       1.0 * SUM(is_late) / COUNT(*) AS late_rate,
       CASE WHEN COUNT(*) < 300 THEN 'few orders, treat with care' ELSE '' END AS note
FROM orders
WHERE is_measurable_delivery = 1
GROUP BY customer_state
ORDER BY late_rate DESC;

-- name: q6_states_at_similar_distance
-- Is Rio de Janeiro (RJ) worse than other states when the seller is equally far away?
SELECT customer_state,
       COUNT(*) AS deliveries,
       SUM(is_late) AS late,
       1.0 * SUM(is_late) / COUNT(*) AS late_rate
FROM orders
WHERE is_measurable_delivery = 1
  AND distance_km BETWEEN 300 AND 500
GROUP BY customer_state
HAVING COUNT(*) >= 300
ORDER BY late_rate DESC;

-- name: q7_factors
-- Question 7: What factors contributed to operational inefficiencies?
-- The data records no delay reason, so we compare late rates between groups.
WITH deliveries AS (
    SELECT * FROM orders WHERE is_measurable_delivery = 1
),
groups AS (
    SELECT 'Seller handover' AS factor,
           CASE is_late_handover WHEN 1 THEN 'Handed over late' ELSE 'Handed over on time' END AS group_name, is_late
    FROM deliveries WHERE is_late_handover IS NOT NULL
    UNION ALL
    SELECT 'Month of purchase',
           CASE WHEN purchase_month IN ('2017-11', '2018-02', '2018-03') THEN 'Three worst months' ELSE 'All other months' END, is_late
    FROM deliveries
    UNION ALL
    SELECT 'Seller location',
           CASE is_same_state WHEN 1 THEN 'Seller in same state' ELSE 'Seller in another state' END, is_late
    FROM deliveries WHERE is_same_state IS NOT NULL
    UNION ALL
    SELECT 'Distance',
           CASE WHEN distance_km <= 100 THEN 'Up to 100 km'
                WHEN distance_km <= 500 THEN '100 to 500 km'
                WHEN distance_km <= 1000 THEN '500 to 1,000 km'
                WHEN distance_km <= 2000 THEN '1,000 to 2,000 km'
                ELSE 'Over 2,000 km' END, is_late
    FROM deliveries WHERE distance_km IS NOT NULL
)
SELECT factor, group_name,
       COUNT(*) AS deliveries,
       SUM(is_late) AS late,
       1.0 * SUM(is_late) / COUNT(*) AS late_rate
FROM groups
GROUP BY factor, group_name
ORDER BY factor, late_rate DESC;

-- name: q7_handover_by_month_group
-- Does late handover still matter once the worst months are separated out?
SELECT CASE WHEN purchase_month IN ('2017-11', '2018-02', '2018-03') THEN 'Three worst months' ELSE 'All other months' END AS month_group,
       CASE is_late_handover WHEN 1 THEN 'Handed over late' ELSE 'Handed over on time' END AS handover,
       COUNT(*) AS deliveries,
       SUM(is_late) AS late,
       1.0 * SUM(is_late) / COUNT(*) AS late_rate
FROM orders
WHERE is_measurable_delivery = 1
  AND is_late_handover IS NOT NULL
GROUP BY month_group, handover
ORDER BY month_group, handover;

-- name: q7_reviews
-- Effect on customers: average review score for late and on-time orders
SELECT CASE is_late WHEN 1 THEN 'Late' ELSE 'On time' END AS delivery,
       COUNT(review_score) AS reviewed_orders,
       AVG(review_score) AS average_score,
       AVG(CASE WHEN review_score <= 2 THEN 1.0 ELSE 0 END) AS share_1_or_2_stars
FROM orders
WHERE is_measurable_delivery = 1
  AND review_score IS NOT NULL
GROUP BY is_late;
