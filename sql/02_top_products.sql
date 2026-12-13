-- Q2. Which products drive the most revenue, and how concentrated is revenue?
WITH product_sales AS (
    SELECT
        stock_code,
        MAX(description)              AS description,
        SUM(quantity)                 AS units_sold,
        ROUND(SUM(revenue), 2)        AS revenue,
        COUNT(DISTINCT invoice)       AS orders
    FROM sales
    GROUP BY stock_code
),
ranked AS (
    SELECT
        *,
        RANK() OVER (ORDER BY revenue DESC)                                   AS revenue_rank,
        ROUND(100.0 * revenue / SUM(revenue) OVER (), 2)                      AS revenue_share_pct,
        ROUND(100.0 * SUM(revenue) OVER (ORDER BY revenue DESC
              ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW)
              / SUM(revenue) OVER (), 2)                                      AS cumulative_share_pct
    FROM product_sales
)
SELECT *
FROM ranked
WHERE revenue_rank <= 20
ORDER BY revenue_rank;
