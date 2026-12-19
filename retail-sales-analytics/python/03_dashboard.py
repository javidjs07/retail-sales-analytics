"""Render three dashboard pages (PNG) that mirror the Power BI report layout. Data comes from SQL."""
import sqlite3, pandas as pd, matplotlib.pyplot as plt, matplotlib.ticker as mt
con = sqlite3.connect("data/retail.db"); q = lambda s: pd.read_sql(s, con)
NAVY, TEAL, ORANGE, GREY, RED = "#1F3A5F", "#2A9D8F", "#E76F51", "#8D99AE", "#C0392B"
plt.rcParams.update({"font.family":"DejaVu Sans","axes.spines.top":False,"axes.spines.right":False,"axes.titleweight":"bold","axes.titlesize":11})
k = lambda x,_: f"${x/1000:,.0f}K"

kpi = q("SELECT SUM(revenue) rev, SUM(profit) pr, COUNT(DISTINCT order_id) o, SUM(revenue)/COUNT(DISTINCT order_id) aov FROM sales").iloc[0]
yoy = q("SELECT year, SUM(revenue) r FROM sales GROUP BY year").set_index("year").r
monthly = q("SELECT year, month, SUM(revenue) r FROM sales GROUP BY year, month")
cat = q("SELECT category, SUM(revenue) r, 100.0*SUM(profit)/SUM(revenue) m FROM sales GROUP BY 1 ORDER BY r")
prod = q("SELECT product_name, category, SUM(revenue) r, 100.0*SUM(profit)/SUM(revenue) m FROM sales GROUP BY 1,2")
dow = q("SELECT weekday, AVG(r) r FROM (SELECT order_date, weekday, SUM(revenue) r FROM sales GROUP BY 1,2) GROUP BY 1")
store = q("SELECT st.store_name, SUM(revenue) r, SUM(revenue)/COUNT(DISTINCT order_id) aov, 1.0*SUM(quantity)/COUNT(DISTINCT order_id) upo FROM sales s JOIN stores st USING(store_id) GROUP BY 1 ORDER BY r DESC")
disc = q("SELECT CASE WHEN discount>0 THEN 'Discounted' ELSE 'Full price' END t, 100.0*SUM(profit)/SUM(revenue) m FROM sales GROUP BY 1")

def cards(fig, items):
    for i,(lab,val,sub) in enumerate(items):
        ax = fig.add_axes([0.04+i*0.24,0.84,0.22,0.12]); ax.axis("off")
        ax.add_patch(plt.Rectangle((0,0),1,1,color="#F1F5F9",transform=ax.transAxes))
        ax.text(.5,.68,val,ha="center",fontsize=22,fontweight="bold",color=NAVY); ax.text(.5,.36,lab,ha="center",fontsize=10,color="#334155")
        ax.text(.5,.10,sub,ha="center",fontsize=8.5,color=TEAL)

# ---- Page 1: Overview ----
fig = plt.figure(figsize=(14,8.2)); fig.patch.set_facecolor("white")
fig.text(.04,.975,"Retail Sales Analytics - Overview (2024-2025)",fontsize=15,fontweight="bold",color=NAVY)
g = (yoy[2025]/yoy[2024]-1)*100
cards(fig,[("Total revenue",f"${kpi.rev/1e6:.2f}M",f"2025 vs 2024: +{g:.1f}%"),("Profit margin",f"{kpi.pr/kpi.rev*100:.1f}%",f"Profit ${kpi.pr/1e6:.2f}M"),
           ("Orders",f"{kpi.o:,.0f}","77.6K baskets"),("Avg order value",f"${kpi.aov:.2f}","per order")])
ax = fig.add_axes([.06,.40,.56,.35])
for y,c,ls in [(2024,GREY,"--"),(2025,NAVY,"-")]:
    d = monthly[monthly.year==y]; ax.plot(d.month,d.r,color=c,ls=ls,lw=2.5,marker="o",label=str(y))
ax.set_xticks(range(1,13)); ax.set_xticklabels(list("JFMAMJJASOND")); ax.yaxis.set_major_formatter(mt.FuncFormatter(k)); ax.legend(frameon=False); ax.set_title("Monthly revenue: Nov-Dec drives the year")
ax.axvspan(10.5,12.5,color=ORANGE,alpha=.12)
ax = fig.add_axes([.70,.40,.26,.35]); ax.barh(cat.category,cat.r,color=TEAL); ax.xaxis.set_major_formatter(mt.FuncFormatter(k)); ax.set_title("Revenue by category")
for i,(r,m) in enumerate(zip(cat.r,cat.m)): ax.text(r,i,f" {m:.0f}% margin",va="center",fontsize=8)
ax.set_xlim(0,cat.r.max()*1.35); ax.set_xticks([0,500000,1000000])
ax = fig.add_axes([.06,.06,.40,.25]); dow = dow.set_index("weekday").reindex(["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"])
ax.bar([d[:3] for d in dow.index],dow.r,color=[ORANGE if d in("Saturday",) else NAVY for d in dow.index]); ax.yaxis.set_major_formatter(mt.FuncFormatter(k)); ax.set_title("Average daily revenue by weekday")
ax = fig.add_axes([.55,.06,.40,.25]); pv = monthly.pivot(index="month",columns="year",values="r"); gr = (pv[2025]/pv[2024]-1)*100
ax.bar(range(1,13),gr.values,color=TEAL); ax.set_xticks(range(1,13)); ax.set_xticklabels(list("JFMAMJJASOND")); ax.axhline(0,color="k",lw=.6); ax.set_title("YoY revenue growth by month (%)")
fig.savefig("dashboard/1_overview.png",dpi=130,bbox_inches="tight"); plt.close()

# ---- Page 2: Products ----
fig = plt.figure(figsize=(14,7.5)); fig.text(.04,.96,"Product Performance",fontsize=15,fontweight="bold",color=NAVY)
top = prod.sort_values("r").tail(10); ax = fig.add_axes([.17,.10,.36,.76])
ax.barh(top.product_name,top.r,color=NAVY); ax.xaxis.set_major_formatter(mt.FuncFormatter(k)); ax.set_title("Top 10 products by revenue")
ax = fig.add_axes([.62,.10,.35,.76]); cols = {"Gifts":ORANGE,"Home":NAVY,"Personal Care":TEAL,"Beverages":"#E9C46A","Snacks":GREY}
for c,d in prod.groupby("category"): ax.scatter(d.r,d.m,s=70,color=cols[c],label=c,alpha=.85)
ax.axvline(prod.r.median(),color="k",ls=":",lw=.8); ax.axhline(prod.m.median(),color="k",ls=":",lw=.8)
ax.text(.32,.97,"HIDDEN GEMS (top-left)\nhigh margin, low sales",transform=ax.transAxes,color=TEAL,fontsize=9,fontweight="bold",va="top")
ax.text(prod.r.max(),prod.m.min()+.5,"VOLUME TRAPS\n(high sales, thin margin)",color=RED,fontsize=9,fontweight="bold",ha="right")
ax.xaxis.set_major_formatter(mt.FuncFormatter(k)); ax.set_ylabel("Profit margin %"); ax.set_xlabel("Revenue"); ax.legend(frameon=False,fontsize=8,loc="center right"); ax.set_title("Revenue vs margin by product")
fig.savefig("dashboard/2_products.png",dpi=130,bbox_inches="tight"); plt.close()

# ---- Page 3: Opportunities ----
fig = plt.figure(figsize=(14,6.5)); fig.text(.04,.96,"Revenue Opportunities",fontsize=15,fontweight="bold",color=NAVY)
ax = fig.add_axes([.05,.12,.40,.72]); ax.bar(store.store_name,store.upo,color=[RED if s=="Airport" else TEAL for s in store.store_name]); ax.set_ylim(0,3.8)
ax.set_title("Units per order by store"); ax.tick_params(axis="x",rotation=25)
for i,v in enumerate(store.upo): ax.text(i,v+.03,f"{v:.2f}",ha="center",fontsize=9)
ax = fig.add_axes([.55,.12,.38,.72]); ax.bar(disc.t,disc.m,color=[RED,TEAL]); ax.set_title("Profit margin: discounted vs full price (%)")
for i,v in enumerate(disc.m): ax.text(i,v+.5,f"{v:.1f}%",ha="center",fontsize=10)
fig.savefig("dashboard/3_opportunities.png",dpi=130,bbox_inches="tight"); plt.close()
print("ok")
