-- Q5. Who are our best customers, and who is about to churn? (RFM segmentation)
-- Recency   = days since last purchase (snapshot = day after the last invoice: 2011-12-10)
-- Frequency = number of distinct orders
-- Monetary  = total revenue
-- Each is scored 1-5 with NTILE (5 = best).
WITH customer AS (
    SELECT
        customer_id,
        CAST(julianday('2011-12-10') - julianday(MAX(invoice_date)) AS INTEGER) AS recency_days,
        COUNT(DISTINCT invoice)                                                 AS frequency,
        ROUND(SUM(revenue), 2)                                                  AS monetary
    FROM sales
    WHERE customer_id IS NOT NULL
    GROUP BY customer_id
),
scored AS (
    SELECT
        *,
        NTILE(5) OVER (ORDER BY recency_days DESC) AS r_score,
        NTILE(5) OVER (ORDER BY frequency ASC)     AS f_score,
        NTILE(5) OVER (ORDER BY monetary ASC)      AS m_score
    FROM customer
),
segmented AS (
    SELECT
        *,
        ROUND((f_score + m_score) / 2.0) AS fm_score
    FROM scored
)
SELECT
    customer_id,
    recency_days,
    frequency,
    monetary,
    r_score,
    f_score,
    m_score,
    CASE
        WHEN r_score >= 4 AND fm_score >= 4 THEN 'Champions'
        WHEN r_score >= 3 AND fm_score >= 3 THEN 'Loyal'
        WHEN r_score >= 4                   THEN 'New / Promising'
        WHEN r_score =  3                   THEN 'Needs Attention'
        WHEN fm_score >= 4                  THEN 'At Risk'
        WHEN r_score =  2                   THEN 'Hibernating'
        ELSE 'Lost'
    END AS segment
FROM segmented
ORDER BY monetary DESC;
