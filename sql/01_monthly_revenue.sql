-- Q1. How are revenue, orders and customers trending month over month?
-- Note: December 2011 only contains data up to the 9th, so it is flagged as partial.
WITH monthly AS (
    SELECT
        strftime('%Y-%m', invoice_date)        AS month,
        ROUND(SUM(revenue), 2)                 AS revenue,
        COUNT(DISTINCT invoice)                AS orders,
        COUNT(DISTINCT customer_id)            AS customers
    FROM sales
    GROUP BY month
)
SELECT
    month,
    revenue,
    orders,
    customers,
    ROUND(revenue / orders, 2)                                         AS avg_order_value,
    ROUND(100.0 * (revenue - LAG(revenue) OVER (ORDER BY month))
          / LAG(revenue) OVER (ORDER BY month), 1)                     AS mom_growth_pct,
    ROUND(100.0 * (revenue - LAG(revenue, 12) OVER (ORDER BY month))
          / LAG(revenue, 12) OVER (ORDER BY month), 1)                 AS yoy_growth_pct,
    CASE WHEN month = '2011-12' THEN 1 ELSE 0 END                      AS is_partial_month
FROM monthly
ORDER BY month;
