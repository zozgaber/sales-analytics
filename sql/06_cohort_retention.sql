-- Q6. What share of new customers come back in the following months? (cohort retention)
-- Cohort = month of a customer's first purchase. month_index 0 = the first-purchase month.
WITH first_purchase AS (
    SELECT customer_id, MIN(strftime('%Y-%m', invoice_date)) AS cohort_month
    FROM sales
    WHERE customer_id IS NOT NULL
    GROUP BY customer_id
),
activity AS (
    SELECT DISTINCT
        s.customer_id,
        f.cohort_month,
        (CAST(strftime('%Y', s.invoice_date) AS INTEGER) * 12 + CAST(strftime('%m', s.invoice_date) AS INTEGER))
      - (CAST(substr(f.cohort_month, 1, 4) AS INTEGER) * 12 + CAST(substr(f.cohort_month, 6, 2) AS INTEGER))
            AS month_index
    FROM sales s
    JOIN first_purchase f USING (customer_id)
),
counts AS (
    SELECT cohort_month, month_index, COUNT(*) AS active_customers
    FROM activity
    GROUP BY cohort_month, month_index
)
SELECT
    c.cohort_month,
    c.month_index,
    c.active_customers,
    s.active_customers                                        AS cohort_size,
    ROUND(100.0 * c.active_customers / s.active_customers, 1) AS retention_pct
FROM counts c
JOIN counts s ON s.cohort_month = c.cohort_month AND s.month_index = 0
ORDER BY c.cohort_month, c.month_index;
