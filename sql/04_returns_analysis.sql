-- Q4. Which products are returned the most (by value), relative to what they sell?
-- Only products with meaningful sales (>= 5,000 revenue) are ranked, to avoid noise.
WITH sold AS (
    SELECT stock_code, MAX(description) AS description, SUM(revenue) AS sold_revenue
    FROM sales
    GROUP BY stock_code
),
returned AS (
    SELECT stock_code, SUM(revenue) AS returned_revenue, COUNT(DISTINCT invoice) AS return_invoices
    FROM returns
    GROUP BY stock_code
)
SELECT
    s.stock_code,
    s.description,
    ROUND(s.sold_revenue, 2)                                      AS sold_revenue,
    ROUND(r.returned_revenue, 2)                                  AS returned_revenue,
    r.return_invoices,
    ROUND(100.0 * r.returned_revenue / s.sold_revenue, 1)         AS return_rate_pct
FROM sold s
JOIN returned r USING (stock_code)
WHERE s.sold_revenue >= 5000
ORDER BY returned_revenue DESC
LIMIT 20;
