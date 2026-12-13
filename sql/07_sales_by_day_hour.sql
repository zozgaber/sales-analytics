-- Q7. When do customers place orders? (day of week x hour), useful for staffing and campaign timing
SELECT
    CASE strftime('%w', invoice_date)
        WHEN '0' THEN '7-Sun' WHEN '1' THEN '1-Mon' WHEN '2' THEN '2-Tue'
        WHEN '3' THEN '3-Wed' WHEN '4' THEN '4-Thu' WHEN '5' THEN '5-Fri'
        WHEN '6' THEN '6-Sat'
    END                                  AS weekday,
    CAST(strftime('%H', invoice_date) AS INTEGER) AS hour,
    COUNT(DISTINCT invoice)              AS orders,
    ROUND(SUM(revenue), 2)               AS revenue
FROM sales
GROUP BY weekday, hour
ORDER BY weekday, hour;
