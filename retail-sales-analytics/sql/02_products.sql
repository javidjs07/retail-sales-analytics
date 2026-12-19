-- 02_products.sql : which products sell best?

-- Top 10 by revenue with cumulative share (Pareto)
WITH p AS (
  SELECT product_name, category, SUM(revenue) AS revenue, SUM(profit) AS profit, SUM(quantity) AS units
  FROM sales GROUP BY product_name, category)
SELECT product_name, category, ROUND(revenue,0) AS revenue, units,
       ROUND(100.0*profit/revenue,1) AS margin_pct,
       ROUND(100.0*SUM(revenue) OVER (ORDER BY revenue DESC)/SUM(revenue) OVER (),1) AS cum_revenue_pct
FROM p ORDER BY revenue DESC LIMIT 10;

-- Category summary
SELECT category, ROUND(SUM(revenue),0) AS revenue, ROUND(SUM(profit),0) AS profit,
       ROUND(100.0*SUM(profit)/SUM(revenue),1) AS margin_pct,
       ROUND(100.0*SUM(revenue)/(SELECT SUM(revenue) FROM sales),1) AS revenue_share_pct
FROM sales GROUP BY category ORDER BY revenue DESC;

-- How many products make 80% of revenue?
WITH p AS (SELECT product_name, SUM(revenue) r FROM sales GROUP BY 1),
c AS (SELECT product_name, r, SUM(r) OVER (ORDER BY r DESC)/SUM(r) OVER () AS cum FROM p)
SELECT COUNT(*) AS products_for_80pct_revenue, (SELECT COUNT(*) FROM p) AS total_products FROM c WHERE cum <= 0.8;
