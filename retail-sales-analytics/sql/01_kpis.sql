-- 01_kpis.sql : headline KPIs (SQLite)
SELECT ROUND(SUM(revenue),0)                          AS total_revenue,
       ROUND(SUM(profit),0)                           AS total_profit,
       ROUND(100.0*SUM(profit)/SUM(revenue),1)        AS profit_margin_pct,
       COUNT(DISTINCT order_id)                       AS orders,
       SUM(quantity)                                  AS units_sold,
       ROUND(SUM(revenue)/COUNT(DISTINCT order_id),2) AS avg_order_value,
       ROUND(1.0*SUM(quantity)/COUNT(DISTINCT order_id),2) AS units_per_order
FROM sales;

-- Year-over-year
SELECT year, ROUND(SUM(revenue),0) AS revenue, ROUND(SUM(profit),0) AS profit,
       COUNT(DISTINCT order_id) AS orders
FROM sales GROUP BY year;
