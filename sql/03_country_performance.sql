-- Q3. Which markets generate the most revenue, and how valuable is each customer there?
SELECT
    country,
    ROUND(SUM(revenue), 2)                                          AS revenue,
    ROUND(100.0 * SUM(revenue) / (SELECT SUM(revenue) FROM sales), 2) AS revenue_share_pct,
    COUNT(DISTINCT invoice)                                         AS orders,
    COUNT(DISTINCT customer_id)                                     AS customers,
    ROUND(SUM(revenue) / COUNT(DISTINCT invoice), 2)                AS avg_order_value,
    ROUND(SUM(CASE WHEN customer_id IS NOT NULL THEN revenue END)
          / NULLIF(COUNT(DISTINCT customer_id), 0), 2)              AS revenue_per_customer
FROM sales
GROUP BY country
ORDER BY revenue DESC;
