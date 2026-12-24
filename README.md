# Retail Sales Analytics

**Keywords:** data analytics, sales dashboard, sql, sqlite, python, power bi, etl, retail, business intelligence


**Business question:** Which products sell best, when are sales highest, and where are revenue opportunities?

An end-to-end analytics project: synthetic shop data → Python cleaning → SQL analysis → Power BI dashboard → five evidence-based findings.

> **Data note:** the dataset is fully **synthetic** (2 years, 6 stores, 40 products, ~163K order lines) so it is safe to publish. Seasonality, a weak store and some product patterns were deliberately built into the generator, then deliberately messed up (duplicates, bad dates, `$` prices, blanks). Findings show the *method*; on real data the numbers would differ.

## Repo structure
| Path | What it is |
|---|---|
| `python/01_generate_data.py` | Creates raw synthetic CSVs (`data/raw/`) |
| `python/02_clean_data.py` | Cleans data, derives revenue/profit, loads SQLite `data/retail.db` |
| `sql/01..04_*.sql` | KPIs, product ranking, time trends, opportunities |
| `notebooks/retail_sales_analysis.ipynb` | Executed walkthrough: profile → clean → SQL → results |
| `python/03_dashboard.py` | Renders dashboard pages from SQL results |
| `dashboard/*.png` | Dashboard screenshots (see note below) |
| `powerbi/POWERBI_BUILD.md` | Data model, DAX measures and page layouts to rebuild in Power BI |
| `data/clean/cleaning_log.csv` | Audit trail of every cleaning step |

**Run it:** `pip install -r requirements.txt` then run the `python/` scripts 01 → 02 → 03; open the SQL files in any SQLite client against `data/retail.db`.

## Cleaning summary
| Step | Rows affected |
|---|---|
| Raw rows | 165,166 |
| Exact duplicates removed | 1,958 |
| Missing unit prices filled from product catalogue | 765 |
| Non-positive quantities removed (no return flag exists) | 484 |
| Segment blanks recovered from other lines of the same order | 2,661 |
| Mixed date formats (ISO and dd/mm/yyyy) standardised | all parsed, 0 lost |
| **Clean rows** | **162,724** |

Assumption: cost is based on undiscounted price × (1 − product margin), so discounts reduce profit.

## Headline KPIs
Revenue **$2.37M** · Profit **$1.01M (42.8% margin)** · **77,621** orders · Avg order value **$30.53** · 2025 revenue **+9.7%** vs 2024.

## Live dashboard
**https://javidjs07.github.io/retail-sales-analytics/**

Interactive version of the dashboard (year filter, live charts). It is served by GitHub Pages from `index.html` and rebuilt by `.github/workflows/refresh-dashboard.yml` every Monday, on any change to `data/raw/` or `python/`, or on demand from the Actions tab. To use real data, replace `data/raw/sales_raw.csv` and the dashboard updates itself.

**Live markets page:** https://javidjs07.github.io/retail-sales-analytics/live.html — live TradingView widgets (ticker, historical chart, market overview) plus a 30-second spot tracker (gold-api.com).

**Live sales page:** https://javidjs07.github.io/retail-sales-analytics/sales-live.html — runs in demo mode with simulated orders. To use real sales: put orders in a Google Sheet with the columns in `data/live_sales_template.csv`, choose File → Share → Publish to web → CSV, and paste that link into `SALES_CSV_URL` at the top of `sales-live.html`.

## Dashboard screenshots
![Overview](dashboard/1_overview.png)
![Products](dashboard/2_products.png)
![Opportunities](dashboard/3_opportunities.png)

*The screenshots above are rendered from the same SQL results with Python (matplotlib), mirroring the Power BI layout in `powerbi/POWERBI_BUILD.md`. Replace them with real Power BI screenshots once you build the report.*

## Five findings

### 1. Sales are concentrated in a few products
Chocolate Box 500g alone is **20.1%** of revenue ($477K). The top 4 products make 50%, and **12 of 40 products (30%) deliver 80%** of revenue. Gifts is 49% of revenue.
**Action:** guarantee stock and prime shelf/online placement for the top 12; review the long tail (28 products ≈ 20% of revenue) for range cuts. *(sql/02_products.sql)*

### 2. Sales peak in Nov–Dec and at the weekend
Nov + Dec = **28.0%** of revenue from 2 of 12 months. December's seasonality index is 202 versus 74 for January (100 = average month). Fri–Sun deliver **50.8%** of revenue; Saturday averages $4,204/day versus $2,634 on Tuesday (+60%). 2025 grew in every month, weakest in February (+2.7%).
**Action:** concentrate staffing, stock and campaigns on Q4 and weekends; use weak months (Jan–Feb) for targeted offers. *(sql/03_time_trends.sql)*

### 3. Discounts cut margin without a visible sales lift
Discounted lines earn a **30.1% margin vs 43.8%** at full price (14,652 discounted lines, 9%). During the 20–30 Nov promotion window, average daily revenue was **$4,203 vs $4,537** earlier in November, with margin down from 43.4% to 40.0%.
**Action:** test promotions against a control (e.g., half the stores) before repeating blanket discounts. *Caveat: no control group exists here, so this shows no lift, not proven no effect.* *(sql/04_opportunities.sql D, E)*

### 4. Airport store has a basket-size problem
Airport earns $26.14 per order against ~$31 elsewhere, because it sells **2.82 units per order vs 3.35–3.37** in other stores. Raising its basket to the network level would add roughly **$46K over two years (~$23K/yr)** (scenario assumption, order count constant).
**Action:** bundle offers and checkout add-ons (travel-size items, multi-buy) at Airport. *(sql/04_opportunities.sql C)*

### 5. Margin mix: volume traps and hidden gems
Toothpaste Whitening (31.8% margin) and Sparkling Water 6pk (33.9%) together bring **$393K (16.6% of revenue)** at margins well below the 42.8% average; +3 margin points on them is worth about **$12K profit**. Conversely, Face Mask 5pk, Lip Balm, Scented Candle and Hand Cream earn **59-67% margin** but only **$37K (1.6%)** of revenue; doubling their sales would add about $23K profit.
**Action:** nudge prices or supplier terms on the traps; give the hidden gems better placement and cross-sell. *(sql/04_opportunities.sql A, B)*

## Limitations
- Synthetic data: patterns reflect how the generator was designed.
- Cost is modelled from catalogue margin, not actual supplier cost.
- Opportunity sizes are scenarios, not forecasts.
- No customer IDs, so repeat-purchase and retention analysis is out of scope.
