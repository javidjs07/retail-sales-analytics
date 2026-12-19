"""Build a self-contained interactive HTML dashboard from the SQLite data (Chart.js, year filter)."""
import sqlite3, json, pandas as pd
con = sqlite3.connect("data/retail.db"); q = lambda s: pd.read_sql(s, con)
D = {}
for key, w in [("all","1=1"),("2024","year=2024"),("2025","year=2025")]:
    k = q(f"SELECT SUM(revenue) rev,SUM(profit) profit,COUNT(DISTINCT order_id) orders,SUM(quantity) units FROM sales WHERE {w}").iloc[0]
    D[key] = dict(
      kpi={c:float(k[c]) for c in k.index},
      category=q(f"SELECT category c,SUM(revenue) rev,100.0*SUM(profit)/SUM(revenue) m FROM sales WHERE {w} GROUP BY 1 ORDER BY rev DESC").round(1).to_dict("records"),
      products=q(f"SELECT product_name p,SUM(revenue) rev,100.0*SUM(profit)/SUM(revenue) m FROM sales WHERE {w} GROUP BY 1 ORDER BY rev DESC LIMIT 10").round(1).to_dict("records"),
      stores=q(f"SELECT st.store_name s,SUM(revenue) rev,COUNT(DISTINCT order_id) o,SUM(quantity) u FROM sales JOIN stores st USING(store_id) WHERE {w} GROUP BY 1 ORDER BY rev DESC").round(1).to_dict("records"),
      weekday=q(f"SELECT weekday d,AVG(r) r FROM (SELECT order_date,weekday,SUM(revenue) r FROM sales WHERE {w} GROUP BY 1,2) GROUP BY 1").round(0).set_index("d").r.to_dict(),
      disc=q(f"SELECT CASE WHEN discount>0 THEN 'Discounted' ELSE 'Full price' END t,100.0*SUM(profit)/SUM(revenue) m FROM sales WHERE {w} GROUP BY 1").round(1).set_index("t").m.to_dict())
m = q("SELECT year,month,SUM(revenue) r FROM sales GROUP BY 1,2")
D["monthly"] = {str(y):[round(float(v)) for v in g.sort_values("month").r] for y,g in m.groupby("year")}
html = open("python/dashboard_template.html").read().replace("__DATA__", json.dumps(D))
open("dashboard/interactive_dashboard.html","w").write(html); print(len(html)//1024,"KB")
