-- 03_time_trends.sql : when are sales highest?

-- Monthly revenue with YoY growth
WITH m AS (SELECT year, month, SUM(revenue) AS revenue FROM sales GROUP BY year, month)
SELECT a.month, ROUND(a.revenue,0) AS rev_2024, ROUND(b.revenue,0) AS rev_2025,
       ROUND(100.0*(b.revenue-a.revenue)/a.revenue,1) AS yoy_pct
FROM m a JOIN m b ON a.month=b.month AND a.year=2024 AND b.year=2025 ORDER BY a.month;

-- Share of annual revenue by month (seasonality index, 100 = average month)
SELECT month, ROUND(100.0*SUM(revenue)/(SELECT SUM(revenue) FROM sales)*12,0) AS seasonality_index
FROM sales GROUP BY month ORDER BY month;

-- Day-of-week pattern (average daily revenue)
WITH d AS (SELECT order_date, weekday, SUM(revenue) AS rev FROM sales GROUP BY 1,2)
SELECT weekday, ROUND(AVG(rev),0) AS avg_daily_revenue FROM d GROUP BY weekday ORDER BY avg_daily_revenue DESC;

-- Q4 share of revenue
SELECT ROUND(100.0*SUM(CASE WHEN month IN (10,11,12) THEN revenue END)/SUM(revenue),1) AS q4_share_pct FROM sales;
