# Power BI build guide (about 30 minutes)

## 1. Load
Get Data → Text/CSV → `data/clean/sales_clean.csv`, plus `data/raw/products.csv` and `data/raw/stores.csv`.
(Alternative: reproduce cleaning in Power Query: remove duplicates; replace `$` in unit_price; Change Type; fill missing price from Products via merge; filter quantity > 0.)

## 2. Model (star schema)
First, in Power Query set `sales[order_date]` to **Date** type (it loads as text). `sales` also carries `category` and `product_name`; hide those two in `sales` and use the versions from `products` on visuals, so slicers filter through the relationship.

- `stores[store_id]` 1 → * `sales[store_id]`
- `products[product_id]` 1 → * `sales[product_id]`
- Create a **Date** table and mark it as date table, relate `Date[Date]` → `sales[order_date]`:
```DAX
Date = ADDCOLUMNS(CALENDAR(DATE(2024,1,1), DATE(2025,12,31)),
  "Year", YEAR([Date]), "MonthNo", MONTH([Date]), "Month", FORMAT([Date],"MMM"), "Weekday", FORMAT([Date],"ddd"))
```
Sort `Month` by `MonthNo`.

## 3. DAX measures
```DAX
Revenue        = SUM(sales[revenue])
Profit         = SUM(sales[profit])
Margin %       = DIVIDE([Profit],[Revenue])
Orders         = DISTINCTCOUNT(sales[order_id])
Avg Order Value = DIVIDE([Revenue],[Orders])
Units per Order = DIVIDE(SUM(sales[quantity]),[Orders])
```
```DAX
Revenue LY     = CALCULATE([Revenue], DATEADD('Date'[Date], -1, YEAR))
Revenue YoY %  = DIVIDE([Revenue]-[Revenue LY],[Revenue LY])
Discounted Margin % = CALCULATE([Margin %], sales[discount] > 0)
Full Price Margin % = CALCULATE([Margin %], sales[discount] = 0)
Revenue Rank   = RANKX(ALL(products[product_name]),[Revenue])
Cumulative Share = 
  VAR r = [Revenue Rank]
  RETURN DIVIDE(
    SUMX(FILTER(ALL(products[product_name]),[Revenue Rank]<=r),[Revenue]),
    CALCULATE([Revenue],ALL(products)))
```

## 4. Pages (match `dashboard/*.png`)
1. **Overview:** 4 KPI cards (Revenue, Margin %, Orders, AOV with YoY), line chart Month × Revenue by Year, bar by Category, column by Weekday, slicers: Year, Region.
2. **Products:** top-10 bar (Top N filter), scatter (X = Revenue, Y = Margin %, Details = product, Legend = category).
3. **Opportunities:** column of Units per Order by store, clustered column Discounted vs Full Price margin.

Take screenshots with File → Export, or Win+Shift+S, and save into `dashboard/`.
