-- 04_opportunities.sql : where is the revenue opportunity?

-- A. Hidden gems: margin above the catalogue median, sales below median
WITH p AS (SELECT product_name, category, SUM(revenue) revenue, SUM(profit)*1.0/SUM(revenue) margin, SUM(quantity) units
           FROM sales GROUP BY 1,2),
med AS (SELECT (SELECT revenue FROM p ORDER BY revenue LIMIT 1 OFFSET (SELECT COUNT(*)/2 FROM p)) AS med_rev,
               (SELECT margin  FROM p ORDER BY margin  LIMIT 1 OFFSET (SELECT COUNT(*)/2 FROM p)) AS med_margin)
SELECT product_name, category, ROUND(revenue,0) AS revenue, ROUND(100*margin,1) AS margin_pct
FROM p, med WHERE revenue < med_rev AND margin > med_margin ORDER BY margin DESC;

-- B. Volume traps: top-quartile revenue but bottom-quartile margin
WITH p AS (SELECT product_name, SUM(revenue) revenue, 100.0*SUM(profit)/SUM(revenue) margin_pct FROM sales GROUP BY 1)
SELECT product_name, ROUND(revenue,0) revenue, ROUND(margin_pct,1) margin_pct FROM p
WHERE revenue >= (SELECT revenue FROM p ORDER BY revenue DESC LIMIT 1 OFFSET (SELECT COUNT(*)/4 FROM p))
ORDER BY margin_pct LIMIT 5;

-- C. Store performance: revenue, AOV, units per order
SELECT st.store_name, st.region, ROUND(SUM(s.revenue),0) AS revenue,
       ROUND(SUM(s.revenue)/COUNT(DISTINCT s.order_id),2) AS aov,
       ROUND(1.0*SUM(s.quantity)/COUNT(DISTINCT s.order_id),2) AS units_per_order
FROM sales s JOIN stores st USING(store_id) GROUP BY 1,2 ORDER BY revenue DESC;

-- D. Promotion impact: margin on discounted vs full-price lines
SELECT CASE WHEN discount>0 THEN 'Discounted' ELSE 'Full price' END AS price_type,
       COUNT(*) AS lines, ROUND(SUM(revenue),0) AS revenue,
       ROUND(100.0*SUM(profit)/SUM(revenue),1) AS margin_pct
FROM sales GROUP BY 1;

-- E. Promo window (20-30 Nov) vs rest of November
SELECT CASE WHEN CAST(strftime('%d',order_date) AS INT)>=20 THEN '20-30 Nov' ELSE '1-19 Nov' END AS window,
       ROUND(SUM(revenue)/COUNT(DISTINCT order_date),0) AS avg_daily_revenue,
       ROUND(100.0*SUM(profit)/SUM(revenue),1) AS margin_pct
FROM sales WHERE month=11 GROUP BY 1;

-- F. Customer segment value
SELECT customer_segment, COUNT(DISTINCT order_id) orders, ROUND(SUM(revenue)/COUNT(DISTINCT order_id),2) AS aov
FROM sales GROUP BY 1 ORDER BY aov DESC;
