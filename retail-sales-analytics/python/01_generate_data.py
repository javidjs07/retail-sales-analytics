"""Generate a synthetic, deliberately messy retail sales dataset (no real customers/shops)."""
import numpy as np, pandas as pd
rng = np.random.default_rng(42)

# ---- Product catalogue: (name, category, price, margin) ----
products = [
 # Beverages
 ("Cold Brew Coffee 500ml","Beverages",4.50,.55),("Sparkling Water 6pk","Beverages",5.99,.35),
 ("Green Tea Box 20","Beverages",4.20,.50),("Orange Juice 1L","Beverages",3.49,.30),
 ("Energy Drink 4pk","Beverages",7.99,.40),("Craft Soda 330ml","Beverages",2.29,.45),
 ("Ground Coffee 250g","Beverages",6.99,.48),("Iced Tea 1L","Beverages",2.99,.38),
 # Snacks
 ("Sea Salt Crisps","Snacks",2.49,.40),("Mixed Nuts 200g","Snacks",5.49,.42),
 ("Dark Chocolate Bar","Snacks",3.29,.45),("Granola Bars 6pk","Snacks",4.79,.38),
 ("Popcorn Sweet & Salty","Snacks",2.99,.50),("Trail Mix 300g","Snacks",6.49,.44),
 ("Rice Crackers","Snacks",2.19,.36),("Fruit Gummies","Snacks",1.99,.52),
 # Home
 ("Scented Candle","Home",12.99,.62),("Ceramic Mug","Home",8.49,.58),
 ("Kitchen Towel 3pk","Home",9.99,.50),("Storage Jar Set","Home",19.99,.46),
 ("Cotton Throw Blanket","Home",34.99,.52),("Bamboo Cutting Board","Home",16.99,.48),
 ("LED Desk Lamp","Home",24.99,.40),("Photo Frame","Home",11.49,.55),
 # Personal Care
 ("Hand Cream 75ml","Personal Care",6.49,.60),("Shampoo 400ml","Personal Care",7.99,.42),
 ("Body Lotion 250ml","Personal Care",9.49,.55),("Face Mask 5pk","Personal Care",8.99,.65),
 ("Toothpaste Whitening","Personal Care",3.99,.33),("Sunscreen SPF50","Personal Care",11.99,.50),
 ("Lip Balm","Personal Care",2.99,.68),("Soap Bar Set","Personal Care",7.49,.52),
 # Gifts & Seasonal
 ("Gift Hamper Small","Gifts",29.99,.45),("Gift Hamper Large","Gifts",59.99,.42),
 ("Greeting Card","Gifts",3.49,.70),("Wrapping Paper Roll","Gifts",4.99,.60),
 ("Advent Calendar","Gifts",14.99,.38),("Chocolate Box 500g","Gifts",18.99,.40),
 ("Festive Candle Trio","Gifts",21.99,.58),("Party Balloons Pack","Gifts",3.99,.65),
]
prod = pd.DataFrame(products, columns=["product_name","category","list_price","margin_pct"])
prod.insert(0,"product_id",[f"P{str(i+1).zfill(3)}" for i in range(len(prod))])

# Popularity: Zipf-like so a few products dominate; override so some high-margin items are under-sold
pop = 1/np.arange(1,len(prod)+1)**0.9
rng.shuffle(pop)
# Deliberate "hidden gems": high margin, low exposure
for name in ["Face Mask 5pk","Lip Balm","Scented Candle","Hand Cream 75ml"]:
    pop[prod.index[prod.product_name==name][0]] *= 0.25
# Deliberate "volume traps": big sellers, thin margin
for name in ["Orange Juice 1L","Toothpaste Whitening","Sparkling Water 6pk"]:
    pop[prod.index[prod.product_name==name][0]] *= 3.0
prod["popularity"] = pop/pop.sum()

stores = pd.DataFrame({
 "store_id":["S01","S02","S03","S04","S05","S06"],
 "store_name":["Downtown","Riverside","Airport","University","Suburban Mall","Online"],
 "region":["Central","North","East","West","South","Online"],
 "weight":[.22,.15,.12,.14,.17,.20]})

season = {1:.80,2:.78,3:.88,4:.92,5:.97,6:1.02,7:1.05,8:1.00,9:.95,10:1.00,11:1.30,12:1.70}
cat_boost = {("Gifts",11):2.0,("Gifts",12):3.5,("Gifts",2):1.8,("Beverages",6):1.3,("Beverages",7):1.5,
             ("Beverages",8):1.3,("Personal Care",6):1.25,("Personal Care",7):1.3,("Home",11):1.4,("Home",12):1.6}
dow = {0:.85,1:.85,2:.9,3:.95,4:1.15,5:1.35,6:1.2}

dates = pd.date_range("2024-01-01","2025-12-31")
rows, oid = [], 100000
for d in dates:
    growth = 1.0 + 0.10*(d.year-2024)            # ~10% YoY growth
    n_orders = int(rng.poisson(95*season[d.month]*dow[d.dayofweek]*growth))
    for _ in range(n_orders):
        oid += 1
        s = rng.choice(stores.store_id, p=stores.weight)
        n_lines = rng.choice([1,2,3,4,5], p=[.40,.30,.15,.10,.05])
        # category-season adjusted product weights
        w = prod.popularity.values * np.array([cat_boost.get((c,d.month),1.0) for c in prod.category])
        pids = rng.choice(prod.product_id, size=n_lines, replace=False, p=w/w.sum())
        seg = rng.choice(["Regular","New","Loyalty"], p=[.5,.25,.25])
        disc_p = .35 if d.month==11 and d.day>=20 else .08  # Black-Friday-style promo window
        for p in pids:
            pr = prod.loc[prod.product_id==p].iloc[0]
            qty = int(rng.choice([1,2,3,4],p=[.6,.25,.10,.05]))
            disc = float(rng.choice([.10,.20,.30])) if rng.random()<disc_p else 0.0
            if s=="S03" and rng.random()<.0: pass
            rows.append([f"O{oid}",d,s,p,qty,pr.list_price,disc,seg])
df = pd.DataFrame(rows,columns=["order_id","order_date","store_id","product_id","quantity","unit_price","discount","customer_segment"])
# Airport underperforms on basket size: trim some quantity
df.loc[(df.store_id=="S03")&(df.quantity>1)&(rng.random(len(df))<.4),"quantity"]=1

# ---------- Inject realistic dirt ----------
raw = df.copy()
raw["order_date"] = raw.order_date.dt.strftime("%Y-%m-%d")
m = rng.random(len(raw))<.03; raw.loc[m,"order_date"] = pd.to_datetime(raw.loc[m,"order_date"]).dt.strftime("%d/%m/%Y")
raw["unit_price"] = raw.unit_price.astype(object)
m = rng.random(len(raw))<.02; raw.loc[m,"unit_price"] = raw.loc[m,"unit_price"].apply(lambda v:f"${v}")
m = rng.random(len(raw))<.005; raw.loc[m,"unit_price"] = np.nan
m = rng.random(len(raw))<.02; raw.loc[m,"customer_segment"] = np.nan
m = rng.random(len(raw))<.03; raw.loc[m,"customer_segment"] = raw.loc[m,"customer_segment"].str.upper()
m = rng.random(len(raw))<.003; raw.loc[m,"quantity"] = -raw.loc[m,"quantity"]
raw = pd.concat([raw, raw.sample(frac=.012, random_state=1)]).sample(frac=1, random_state=2).reset_index(drop=True)

raw.to_csv("data/raw/sales_raw.csv", index=False)
prod.drop(columns="popularity").to_csv("data/raw/products.csv", index=False)
stores.drop(columns="weight").to_csv("data/raw/stores.csv", index=False)
print(len(raw),"raw rows;", raw.order_id.nunique(),"orders")
