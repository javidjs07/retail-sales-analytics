"""Clean raw sales data and load it into SQLite. Every step is logged for the README audit trail."""
import pandas as pd, numpy as np, sqlite3
log = []
sales = pd.read_csv("data/raw/sales_raw.csv", dtype={"unit_price":str})
prods = pd.read_csv("data/raw/products.csv"); stores = pd.read_csv("data/raw/stores.csv")
log.append(("raw rows", len(sales)))

# 1. duplicates
n = sales.duplicated().sum(); sales = sales.drop_duplicates(); log.append(("exact duplicate rows removed", int(n)))
# 2. dates: two formats present
iso = pd.to_datetime(sales.order_date, format="%Y-%m-%d", errors="coerce")
alt = pd.to_datetime(sales.order_date, format="%d/%m/%Y", errors="coerce")
sales["order_date"] = iso.fillna(alt)
log.append(("unparseable dates dropped", int(sales.order_date.isna().sum()))); sales = sales.dropna(subset=["order_date"])
# 3. price: strip "$", cast, fill missing from catalogue list price
sales["unit_price"] = pd.to_numeric(sales.unit_price.str.replace("$","",regex=False), errors="coerce")
miss = sales.unit_price.isna().sum()
sales = sales.merge(prods[["product_id","list_price","category","product_name","margin_pct"]], on="product_id", how="left")
sales["unit_price"] = sales.unit_price.fillna(sales.list_price); log.append(("missing prices imputed from catalogue", int(miss)))
# 4. invalid quantity
bad = (sales.quantity<=0).sum(); sales = sales[sales.quantity>0]; log.append(("non-positive quantities removed", int(bad)))
# 5. segment standardise
sales["customer_segment"] = sales.customer_segment.str.title()
# segment is an order-level attribute: recover blanks from other lines of the same order
filled = sales.groupby("order_id")["customer_segment"].transform("first")
log.append(("segment blanks recovered from same order", int(sales.customer_segment.isna().sum()-filled.isna().sum())))
sales["customer_segment"] = filled.fillna("Unknown")
# 6. derived columns
sales["gross_sales"] = sales.quantity*sales.unit_price
sales["revenue"] = (sales.gross_sales*(1-sales.discount)).round(2)
sales["cost"] = (sales.quantity*sales.unit_price*(1-sales.margin_pct)).round(2)   # cost based on undiscounted price
sales["profit"] = (sales.revenue-sales.cost).round(2)
sales = sales.drop(columns=["list_price","margin_pct"])
sales["year"]=sales.order_date.dt.year; sales["month"]=sales.order_date.dt.month
sales["year_month"]=sales.order_date.dt.strftime("%Y-%m"); sales["weekday"]=sales.order_date.dt.day_name()
sales["order_date"]=sales.order_date.dt.strftime("%Y-%m-%d")
log.append(("clean rows", len(sales)))

sales.to_csv("data/clean/sales_clean.csv", index=False)
con = sqlite3.connect("data/retail.db")
sales.to_sql("sales", con, if_exists="replace", index=False)
prods.to_sql("products", con, if_exists="replace", index=False)
stores.to_sql("stores", con, if_exists="replace", index=False)
con.close()
pd.DataFrame(log, columns=["step","rows"]).to_csv("data/clean/cleaning_log.csv", index=False)
print(pd.DataFrame(log, columns=["step","rows"]))
