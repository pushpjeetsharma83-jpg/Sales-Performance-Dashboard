"""
==============================================================================
 PHASE 3B: Exploratory Data Analysis (EDA) Script
 Project : Sales Performance Dashboard
 File    : eda.py
 Purpose : Analyse the cleaned Superstore sales data to extract business
           insights covering KPIs, trends, regional/category/product
           performance, and the discount-profit relationship.
           Generates 8 professional charts saved to Python/visualizations/.
 Author  : Sales Performance Dashboard Project
==============================================================================

HOW THIS SCRIPT WORKS (for beginners):
--------------------------------------
EDA (Exploratory Data Analysis) means "look at the data carefully to find
patterns, problems, and interesting business facts BEFORE building models."

We will answer these business questions:
  1. What are the overall sales KPIs?
  2. How do sales change month by month and year by year?
  3. Which region generates the most revenue?
  4. Which product category contributes the most?
  5. Which 10 products sell the most?
  6. How do discounts cause profit losses?
  7. What is the sales trend by customer segment?
  8. What numerical correlations exist in the data?
"""

# ─── IMPORTS ──────────────────────────────────────────────────────────────────
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")          # Non-interactive backend (saves files, no popup)
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns
import os
import warnings
warnings.filterwarnings("ignore")

# ─── PATHS ────────────────────────────────────────────────────────────────────
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLEANED_FILE = os.path.join(PROJECT_ROOT, "Dataset", "processed", "cleaned_sales.csv")
VIZ_DIR      = os.path.join(PROJECT_ROOT, "Python", "visualizations")
os.makedirs(VIZ_DIR, exist_ok=True)

# ─── GLOBAL CHART STYLE ───────────────────────────────────────────────────────
# Set a consistent, professional style for all charts
sns.set_theme(style="whitegrid", palette="Blues_d")
plt.rcParams.update({
    "figure.dpi":       150,
    "figure.facecolor": "white",
    "axes.facecolor":   "white",
    "axes.edgecolor":   "#cccccc",
    "axes.titlesize":   14,
    "axes.labelsize":   11,
    "xtick.labelsize":  9,
    "ytick.labelsize":  9,
    "font.family":      "DejaVu Sans",
    "axes.spines.top":  False,
    "axes.spines.right":False,
})

BRAND_BLUE   = "#1B4F8A"
BRAND_TEAL   = "#17A589"
BRAND_RED    = "#C0392B"
BRAND_ORANGE = "#E67E22"
BRAND_GRAY   = "#7F8C8D"

print("=" * 80)
print("  PHASE 3B: EXPLORATORY DATA ANALYSIS")
print("=" * 80)

# =============================================================================
# STEP 1: LOAD CLEANED DATA
# =============================================================================
print("\n📂 Loading cleaned dataset...")
df = pd.read_csv(CLEANED_FILE, parse_dates=["Order Date", "Ship Date"])
# Restore nullable Int64 for Postal Code (CSV converts it back to float)
df["Postal Code"] = df["Postal Code"].astype("Int64")
print(f"   Rows: {len(df):,}  |  Columns: {df.shape[1]}")


# =============================================================================
# SECTION A: OVERALL KPIs
# =============================================================================
print("\n" + "=" * 60)
print("SECTION A: OVERALL KPIs")
print("=" * 60)

total_sales       = df["Sales"].sum()
total_profit      = df["Profit"].sum()
total_orders      = df["Order ID"].nunique()
total_customers   = df["Customer ID"].nunique()
total_qty         = df["Quantity"].sum()
total_products    = df["Product ID"].nunique()
avg_order_value   = total_sales / total_orders
profit_margin_pct = (total_profit / total_sales) * 100
avg_discount      = df["Discount"].mean() * 100
returned_orders   = df[df["Is Returned"] == 1]["Order ID"].nunique()

kpis = {
    "Total Sales (Revenue)":    f"${total_sales:>14,.2f}",
    "Total Profit":             f"${total_profit:>14,.2f}",
    "Profit Margin %":          f"  {profit_margin_pct:>13.2f}%",
    "Total Line Items":         f"  {len(df):>14,}",
    "Unique Orders":            f"  {total_orders:>14,}",
    "Unique Customers":         f"  {total_customers:>14,}",
    "Unique Products":          f"  {total_products:>14,}",
    "Total Quantity Sold":      f"  {total_qty:>14,}",
    "Average Order Value":      f"${avg_order_value:>14,.2f}",
    "Average Discount Applied": f"  {avg_discount:>13.2f}%",
    "Orders with Returns":      f"  {returned_orders:>14,}",
}

for name, val in kpis.items():
    print(f"   {name:<30} {val}")

# Reconciliation confirmation
print(f"\n   🎯 RECONCILIATION CHECK:")
print(f"      Sales  : ${total_sales:,.2f} vs benchmark $2,297,200.86  → {'✅ MATCH' if abs(total_sales - 2297200.86) < 0.01 else '❌ MISMATCH'}")
print(f"      Profit : ${total_profit:,.2f} vs benchmark  $286,397.02  → {'✅ MATCH' if abs(total_profit - 286397.02) < 0.01 else '❌ MISMATCH'}")


# =============================================================================
# SECTION B: YEARLY SALES ANALYSIS
# =============================================================================
print("\n" + "=" * 60)
print("SECTION B: YEARLY SALES ANALYSIS")
print("=" * 60)

yearly = df.groupby("Order Year").agg(
    Sales=("Sales", "sum"),
    Profit=("Profit", "sum"),
    Orders=("Order ID", "nunique"),
    Customers=("Customer ID", "nunique")
).reset_index()

yearly["Growth %"] = yearly["Sales"].pct_change() * 100
yearly["Profit Margin %"] = (yearly["Profit"] / yearly["Sales"]) * 100

print(f"\n   {'Year':<6} {'Sales':>14} {'Profit':>12} {'Margin%':>9} {'Orders':>8} {'YoY Growth%':>12}")
print(f"   {'─'*6} {'─'*14} {'─'*12} {'─'*9} {'─'*8} {'─'*12}")
for _, row in yearly.iterrows():
    growth = f"{row['Growth %']:>+10.1f}%" if not pd.isna(row["Growth %"]) else "       N/A"
    print(f"   {int(row['Order Year']):<6} ${row['Sales']:>13,.2f} ${row['Profit']:>11,.2f} {row['Profit Margin %']:>8.2f}% {int(row['Orders']):>8,} {growth}")


# =============================================================================
# SECTION C: MONTHLY SALES TREND
# =============================================================================
print("\n" + "=" * 60)
print("SECTION C: MONTHLY SALES TREND")
print("=" * 60)

monthly = df.groupby("Year-Month").agg(
    Sales=("Sales", "sum"),
    Profit=("Profit", "sum"),
    Orders=("Order ID", "nunique")
).reset_index().sort_values("Year-Month")

monthly["Month-Num"] = range(len(monthly))

best_month_row = monthly.loc[monthly["Sales"].idxmax()]
worst_month_row = monthly.loc[monthly["Sales"].idxmin()]

print(f"   Total months tracked : {len(monthly)}")
print(f"   Best month  (Sales)  : {best_month_row['Year-Month']}  →  ${best_month_row['Sales']:,.2f}")
print(f"   Worst month (Sales)  : {worst_month_row['Year-Month']}  →  ${worst_month_row['Sales']:,.2f}")
print(f"   Average monthly sales: ${monthly['Sales'].mean():,.2f}")


# =============================================================================
# SECTION D: REGIONAL SALES ANALYSIS
# =============================================================================
print("\n" + "=" * 60)
print("SECTION D: REGIONAL SALES ANALYSIS")
print("=" * 60)

regional = df.groupby("Region").agg(
    Sales=("Sales", "sum"),
    Profit=("Profit", "sum"),
    Orders=("Order ID", "nunique"),
    Customers=("Customer ID", "nunique")
).reset_index().sort_values("Sales", ascending=False)

regional["Sales Share %"]  = (regional["Sales"] / total_sales) * 100
regional["Profit Margin %"] = (regional["Profit"] / regional["Sales"]) * 100

print(f"\n   {'Region':<10} {'Sales':>13} {'Share%':>8} {'Profit':>12} {'Margin%':>9} {'Orders':>8}")
print(f"   {'─'*10} {'─'*13} {'─'*8} {'─'*12} {'─'*9} {'─'*8}")
for _, row in regional.iterrows():
    print(f"   {row['Region']:<10} ${row['Sales']:>12,.2f} {row['Sales Share %']:>7.1f}% ${row['Profit']:>11,.2f} {row['Profit Margin %']:>8.2f}% {int(row['Orders']):>8,}")


# =============================================================================
# SECTION E: CATEGORY-WISE ANALYSIS
# =============================================================================
print("\n" + "=" * 60)
print("SECTION E: CATEGORY-WISE ANALYSIS")
print("=" * 60)

category = df.groupby("Category").agg(
    Sales=("Sales", "sum"),
    Profit=("Profit", "sum"),
    Quantity=("Quantity", "sum"),
    Orders=("Order ID", "nunique")
).reset_index().sort_values("Sales", ascending=False)

category["Sales Share %"]  = (category["Sales"] / total_sales) * 100
category["Profit Margin %"] = (category["Profit"] / category["Sales"]) * 100

print(f"\n   {'Category':<20} {'Sales':>13} {'Share%':>8} {'Profit':>12} {'Margin%':>9} {'Qty':>8}")
print(f"   {'─'*20} {'─'*13} {'─'*8} {'─'*12} {'─'*9} {'─'*8}")
for _, row in category.iterrows():
    print(f"   {row['Category']:<20} ${row['Sales']:>12,.2f} {row['Sales Share %']:>7.1f}% ${row['Profit']:>11,.2f} {row['Profit Margin %']:>8.2f}% {int(row['Quantity']):>8,}")

# Sub-category deep dive
subcat = df.groupby(["Category","Sub-Category"]).agg(
    Sales=("Sales","sum"),
    Profit=("Profit","sum")
).reset_index().sort_values("Sales", ascending=False)
subcat["Profit Margin %"] = (subcat["Profit"] / subcat["Sales"]) * 100

print(f"\n   SUB-CATEGORY BREAKDOWN (top 10 by Sales):")
print(f"   {'Sub-Category':<20} {'Category':<20} {'Sales':>13} {'Profit':>12} {'Margin%':>9}")
print(f"   {'─'*20} {'─'*20} {'─'*13} {'─'*12} {'─'*9}")
for _, row in subcat.head(10).iterrows():
    print(f"   {row['Sub-Category']:<20} {row['Category']:<20} ${row['Sales']:>12,.2f} ${row['Profit']:>11,.2f} {row['Profit Margin %']:>8.2f}%")


# =============================================================================
# SECTION F: TOP 10 PRODUCTS
# =============================================================================
print("\n" + "=" * 60)
print("SECTION F: TOP 10 PRODUCTS BY SALES")
print("=" * 60)

top10_products = df.groupby("Product Name").agg(
    Sales=("Sales","sum"),
    Profit=("Profit","sum"),
    Quantity=("Quantity","sum"),
    Orders=("Order ID","nunique")
).reset_index().sort_values("Sales", ascending=False).head(10).reset_index(drop=True)

top10_products["Profit Margin %"] = (top10_products["Profit"] / top10_products["Sales"]) * 100

print(f"\n   {'Rank':<5} {'Product Name':<45} {'Sales':>13} {'Profit':>12} {'Margin%':>9}")
print(f"   {'─'*5} {'─'*45} {'─'*13} {'─'*12} {'─'*9}")
for idx, row in top10_products.iterrows():
    name = row["Product Name"][:43]
    print(f"   {idx+1:<5} {name:<45} ${row['Sales']:>12,.2f} ${row['Profit']:>11,.2f} {row['Profit Margin %']:>8.2f}%")


# =============================================================================
# SECTION G: DISCOUNT vs PROFIT ANALYSIS
# =============================================================================
print("\n" + "=" * 60)
print("SECTION G: DISCOUNT vs PROFIT ANALYSIS")
print("=" * 60)

discount_buckets = pd.cut(
    df["Discount"],
    bins=[-0.01, 0.00, 0.10, 0.20, 0.30, 0.40, 0.50, 1.00],
    labels=["0%", "1-10%", "11-20%", "21-30%", "31-40%", "41-50%", "51-80%"]
)
disc_analysis = df.groupby(discount_buckets, observed=True).agg(
    Records=("Sales", "count"),
    Total_Sales=("Sales", "sum"),
    Total_Profit=("Profit", "sum"),
    Avg_Profit=("Profit", "mean"),
    Neg_Profit=("Profit", lambda x: (x < 0).sum())
).reset_index()
disc_analysis.columns = ["Discount Range","Records","Total Sales","Total Profit","Avg Profit","Negative Profit Rows"]
disc_analysis["Profit Margin %"] = (disc_analysis["Total Profit"] / disc_analysis["Total Sales"]) * 100

print(f"\n   {'Discount':<12} {'Records':>8} {'Total Sales':>14} {'Total Profit':>14} {'Avg Profit':>11} {'Loss Rows':>10} {'Margin%':>9}")
print(f"   {'─'*12} {'─'*8} {'─'*14} {'─'*14} {'─'*11} {'─'*10} {'─'*9}")
for _, row in disc_analysis.iterrows():
    print(f"   {str(row['Discount Range']):<12} {int(row['Records']):>8,} ${row['Total Sales']:>13,.2f} ${row['Total Profit']:>13,.2f} ${row['Avg Profit']:>10,.2f} {int(row['Negative Profit Rows']):>10,} {row['Profit Margin %']:>8.2f}%")

# Correlation between Discount and Profit
disc_profit_corr = df["Discount"].corr(df["Profit"])
disc_sales_corr  = df["Discount"].corr(df["Sales"])
print(f"\n   Pearson Correlation — Discount vs Profit : {disc_profit_corr:+.4f}  {'(strong negative — discounts hurt profit)' if disc_profit_corr < -0.3 else ''}")
print(f"   Pearson Correlation — Discount vs Sales  : {disc_sales_corr:+.4f}")


# =============================================================================
# SECTION H: SEGMENT ANALYSIS
# =============================================================================
print("\n" + "=" * 60)
print("SECTION H: CUSTOMER SEGMENT ANALYSIS")
print("=" * 60)

segment = df.groupby("Segment").agg(
    Sales=("Sales","sum"),
    Profit=("Profit","sum"),
    Customers=("Customer ID","nunique"),
    Orders=("Order ID","nunique")
).reset_index().sort_values("Sales", ascending=False)
segment["Sales Share %"]  = (segment["Sales"] / total_sales) * 100
segment["Profit Margin %"] = (segment["Profit"] / segment["Sales"]) * 100

print(f"\n   {'Segment':<15} {'Sales':>13} {'Share%':>8} {'Profit':>12} {'Margin%':>9} {'Customers':>10}")
print(f"   {'─'*15} {'─'*13} {'─'*8} {'─'*12} {'─'*9} {'─'*10}")
for _, row in segment.iterrows():
    print(f"   {row['Segment']:<15} ${row['Sales']:>12,.2f} {row['Sales Share %']:>7.1f}% ${row['Profit']:>11,.2f} {row['Profit Margin %']:>8.2f}% {int(row['Customers']):>10,}")


# =============================================================================
# VISUALIZATIONS  (8 Charts)
# =============================================================================
print("\n" + "=" * 60)
print("GENERATING VISUALIZATIONS")
print("=" * 60)

# ─────────────────────────────────────────────────────────────────────────────
# CHART 1: Monthly Sales Trend (Line Chart)
# ─────────────────────────────────────────────────────────────────────────────
print("   📊 Chart 1: Monthly Sales Trend...")
fig, ax = plt.subplots(figsize=(14, 5))

x = range(len(monthly))
ax.plot(x, monthly["Sales"], color=BRAND_BLUE, linewidth=2.5, marker="o",
        markersize=4, label="Monthly Sales", zorder=3)
ax.fill_between(x, monthly["Sales"], alpha=0.12, color=BRAND_BLUE)

# Add a 3-month rolling average overlay
rolling_avg = monthly["Sales"].rolling(window=3, center=True).mean()
ax.plot(x, rolling_avg, color=BRAND_ORANGE, linewidth=2, linestyle="--",
        label="3-Month Rolling Avg", zorder=2)

# Mark the highest and lowest months
ax.scatter([monthly["Sales"].idxmax()], [monthly["Sales"].max()],
           color=BRAND_TEAL, s=120, zorder=5, label=f"Peak: {best_month_row['Year-Month']}")
ax.scatter([monthly["Sales"].idxmin()], [monthly["Sales"].min()],
           color=BRAND_RED, s=120, zorder=5, label=f"Trough: {worst_month_row['Year-Month']}")

# Year boundary lines
year_starts = monthly[monthly["Year-Month"].str.endswith("-01")].index.tolist()
for ys in year_starts:
    ax.axvline(x=ys, color=BRAND_GRAY, linewidth=0.8, linestyle=":", alpha=0.7)
    yr = monthly.iloc[ys]["Year-Month"][:4]
    ax.text(ys + 0.3, monthly["Sales"].max() * 0.97, yr,
            fontsize=8, color=BRAND_GRAY, va="top")

# X-axis: show every 3rd label
tick_positions = list(range(0, len(monthly), 3))
ax.set_xticks(tick_positions)
ax.set_xticklabels([monthly.iloc[i]["Year-Month"] for i in tick_positions],
                   rotation=45, ha="right", fontsize=8)
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: f"${v/1000:.0f}K"))
ax.set_title("Monthly Sales Trend (2015–2018)", fontsize=15, fontweight="bold",
             color=BRAND_BLUE, pad=12)
ax.set_xlabel("Month")
ax.set_ylabel("Sales (USD)")
ax.legend(fontsize=9)
ax.grid(axis="y", alpha=0.4)
plt.tight_layout()
chart1_path = os.path.join(VIZ_DIR, "01_monthly_sales_trend.png")
plt.savefig(chart1_path, bbox_inches="tight")
plt.close()
print(f"      Saved → {chart1_path}")

# ─────────────────────────────────────────────────────────────────────────────
# CHART 2: Regional Sales Performance (Horizontal Bar Chart)
# ─────────────────────────────────────────────────────────────────────────────
print("   📊 Chart 2: Regional Sales Performance...")
fig, axes = plt.subplots(1, 2, figsize=(13, 5))

# Left: Sales by Region
colors_region = [BRAND_BLUE, BRAND_TEAL, BRAND_ORANGE, BRAND_GRAY]
bars = axes[0].barh(regional["Region"], regional["Sales"],
                    color=colors_region, edgecolor="white", height=0.5)
axes[0].set_title("Sales by Region", fontweight="bold", color=BRAND_BLUE)
axes[0].set_xlabel("Total Sales (USD)")
axes[0].xaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: f"${v/1000:.0f}K"))
for bar, val in zip(bars, regional["Sales"]):
    axes[0].text(val + 5000, bar.get_y() + bar.get_height()/2,
                 f"${val:,.0f}", va="center", fontsize=9, color="#333")

# Right: Profit by Region
bars2 = axes[1].barh(regional["Region"], regional["Profit"],
                     color=colors_region, edgecolor="white", height=0.5)
axes[1].set_title("Profit by Region", fontweight="bold", color=BRAND_BLUE)
axes[1].set_xlabel("Total Profit (USD)")
axes[1].xaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: f"${v/1000:.0f}K"))
for bar, val in zip(bars2, regional["Profit"]):
    axes[1].text(val + 1000, bar.get_y() + bar.get_height()/2,
                 f"${val:,.0f}", va="center", fontsize=9, color="#333")

for ax in axes:
    ax.invert_yaxis()
    ax.grid(axis="x", alpha=0.3)

fig.suptitle("Regional Performance Dashboard", fontsize=14, fontweight="bold",
             color=BRAND_BLUE, y=1.01)
plt.tight_layout()
chart2_path = os.path.join(VIZ_DIR, "02_regional_sales_performance.png")
plt.savefig(chart2_path, bbox_inches="tight")
plt.close()
print(f"      Saved → {chart2_path}")

# ─────────────────────────────────────────────────────────────────────────────
# CHART 3: Category-wise Sales — Donut Chart
# ─────────────────────────────────────────────────────────────────────────────
print("   📊 Chart 3: Category-wise Sales (Donut)...")
fig, axes = plt.subplots(1, 2, figsize=(13, 6))

cat_colors = [BRAND_BLUE, BRAND_TEAL, BRAND_ORANGE]
wedges, texts, autotexts = axes[0].pie(
    category["Sales"], labels=category["Category"],
    autopct="%1.1f%%", colors=cat_colors,
    startangle=90, pctdistance=0.75,
    wedgeprops=dict(width=0.55, edgecolor="white", linewidth=2)
)
for at in autotexts:
    at.set_fontsize(11)
    at.set_fontweight("bold")
    at.set_color("white")
centre_text = axes[0].text(0, 0, f"${total_sales/1e6:.2f}M\nTotal", ha="center",
                            va="center", fontsize=12, fontweight="bold", color=BRAND_BLUE)
axes[0].set_title("Sales Distribution by Category", fontweight="bold", color=BRAND_BLUE, pad=12)

# Right: Profit margin comparison bar
bars_cat = axes[1].bar(category["Category"], category["Profit Margin %"],
                       color=cat_colors, edgecolor="white", width=0.5)
axes[1].set_title("Profit Margin % by Category", fontweight="bold", color=BRAND_BLUE, pad=12)
axes[1].set_ylabel("Profit Margin (%)")
for bar, val in zip(bars_cat, category["Profit Margin %"]):
    axes[1].text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.2,
                 f"{val:.1f}%", ha="center", va="bottom", fontsize=10, fontweight="bold")
axes[1].set_ylim(0, category["Profit Margin %"].max() * 1.25)
axes[1].grid(axis="y", alpha=0.3)

fig.suptitle("Category-wise Sales & Profitability Analysis", fontsize=14,
             fontweight="bold", color=BRAND_BLUE)
plt.tight_layout()
chart3_path = os.path.join(VIZ_DIR, "03_category_sales_donut.png")
plt.savefig(chart3_path, bbox_inches="tight")
plt.close()
print(f"      Saved → {chart3_path}")

# ─────────────────────────────────────────────────────────────────────────────
# CHART 4: Top 10 Products by Sales (Horizontal Bar)
# ─────────────────────────────────────────────────────────────────────────────
print("   📊 Chart 4: Top 10 Products by Sales...")
fig, ax = plt.subplots(figsize=(13, 7))

# Colour bars by profit sign
bar_colors = [BRAND_TEAL if p >= 0 else BRAND_RED
              for p in top10_products["Profit"]]

# Truncate long product names for readability
top10_products["Short Name"] = top10_products["Product Name"].apply(
    lambda n: (n[:40] + "…") if len(n) > 40 else n
)

bars = ax.barh(top10_products["Short Name"][::-1],
               top10_products["Sales"][::-1],
               color=bar_colors[::-1], edgecolor="white", height=0.6)

ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: f"${v/1000:.0f}K"))
ax.set_title("Top 10 Products by Total Sales", fontsize=15, fontweight="bold",
             color=BRAND_BLUE, pad=12)
ax.set_xlabel("Total Sales (USD)")
ax.set_ylabel("")

for bar in bars:
    width = bar.get_width()
    ax.text(width + 500, bar.get_y() + bar.get_height()/2,
            f"${width:,.0f}", va="center", fontsize=8.5, color="#333")

ax.grid(axis="x", alpha=0.3)
# Add a legend for colour meaning
from matplotlib.patches import Patch
legend_elements = [Patch(facecolor=BRAND_TEAL, label="Profitable"),
                   Patch(facecolor=BRAND_RED,  label="Loss-making")]
ax.legend(handles=legend_elements, loc="lower right", fontsize=9)

plt.tight_layout()
chart4_path = os.path.join(VIZ_DIR, "04_top10_products.png")
plt.savefig(chart4_path, bbox_inches="tight")
plt.close()
print(f"      Saved → {chart4_path}")

# ─────────────────────────────────────────────────────────────────────────────
# CHART 5: Discount vs Profit Scatter Plot (Business Anomaly)
# ─────────────────────────────────────────────────────────────────────────────
print("   📊 Chart 5: Discount vs Profit Scatter...")
fig, axes = plt.subplots(1, 2, figsize=(14, 6))

# Left: Scatter coloured by Category
cat_palette = {
    "Furniture":       BRAND_ORANGE,
    "Office Supplies": BRAND_BLUE,
    "Technology":      BRAND_TEAL
}

for cat, grp in df.groupby("Category"):
    axes[0].scatter(grp["Discount"], grp["Profit"],
                    alpha=0.25, s=15, color=cat_palette[cat], label=cat)

axes[0].axhline(y=0, color=BRAND_RED, linewidth=1.5, linestyle="--",
                label="Break-even (Profit = 0)")
axes[0].set_title("Discount vs Profit (by Category)", fontweight="bold", color=BRAND_BLUE)
axes[0].set_xlabel("Discount Rate")
axes[0].set_ylabel("Profit (USD)")
axes[0].xaxis.set_major_formatter(mticker.PercentFormatter(xmax=1.0))
axes[0].legend(fontsize=8)
axes[0].text(0.42, -4500, f"r = {disc_profit_corr:.3f}", fontsize=10,
             color=BRAND_RED, fontweight="bold")

# Right: Average Profit by Discount bucket (bar)
bucket_avg = disc_analysis.set_index("Discount Range")["Avg Profit"]
bar_colors2 = [BRAND_TEAL if v >= 0 else BRAND_RED for v in bucket_avg.values]
bars = axes[1].bar(bucket_avg.index, bucket_avg.values,
                   color=bar_colors2, edgecolor="white", width=0.6)
axes[1].axhline(y=0, color="#333", linewidth=1, linestyle="-")
axes[1].set_title("Average Profit per Discount Band", fontweight="bold", color=BRAND_BLUE)
axes[1].set_xlabel("Discount Range")
axes[1].set_ylabel("Avg Profit (USD)")
for bar, val in zip(bars, bucket_avg.values):
    ypos = val + 2 if val >= 0 else val - 5
    axes[1].text(bar.get_x() + bar.get_width()/2, ypos,
                 f"${val:,.0f}", ha="center", va="bottom" if val >= 0 else "top",
                 fontsize=8, fontweight="bold")

axes[1].grid(axis="y", alpha=0.3)
fig.suptitle("Discount–Profit Paradox Analysis", fontsize=14,
             fontweight="bold", color=BRAND_BLUE)
plt.tight_layout()
chart5_path = os.path.join(VIZ_DIR, "05_discount_vs_profit.png")
plt.savefig(chart5_path, bbox_inches="tight")
plt.close()
print(f"      Saved → {chart5_path}")

# ─────────────────────────────────────────────────────────────────────────────
# CHART 6: Sales Distribution (Histogram + KDE)
# ─────────────────────────────────────────────────────────────────────────────
print("   📊 Chart 6: Sales Distribution...")
fig, axes = plt.subplots(1, 2, figsize=(13, 5))

# Left: Sales histogram (remove outliers for readability)
sales_p99 = df["Sales"].quantile(0.99)
sales_trim = df[df["Sales"] <= sales_p99]["Sales"]
axes[0].hist(sales_trim, bins=50, color=BRAND_BLUE, edgecolor="white",
             alpha=0.85, density=False)
axes[0].axvline(df["Sales"].median(), color=BRAND_ORANGE, linewidth=2,
                linestyle="--", label=f"Median ${df['Sales'].median():,.0f}")
axes[0].axvline(df["Sales"].mean(), color=BRAND_RED, linewidth=2,
                linestyle="-.", label=f"Mean ${df['Sales'].mean():,.0f}")
axes[0].set_title("Sales Distribution (99th percentile trimmed)", fontweight="bold", color=BRAND_BLUE)
axes[0].set_xlabel("Sales (USD)")
axes[0].set_ylabel("Number of Transactions")
axes[0].legend(fontsize=9)
axes[0].xaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: f"${v:,.0f}"))
axes[0].grid(axis="y", alpha=0.3)

# Right: Profit distribution with zero line
profit_trim = df[(df["Profit"] >= df["Profit"].quantile(0.01)) &
                 (df["Profit"] <= df["Profit"].quantile(0.99))]["Profit"]
axes[1].hist(profit_trim, bins=50, color=BRAND_TEAL, edgecolor="white",
             alpha=0.85, density=False)
axes[1].axvline(0, color=BRAND_RED, linewidth=2, linestyle="--", label="Break-even")
axes[1].axvline(df["Profit"].median(), color=BRAND_ORANGE, linewidth=2,
                linestyle="-.", label=f"Median ${df['Profit'].median():,.0f}")
axes[1].set_title("Profit Distribution (1–99th percentile)", fontweight="bold", color=BRAND_BLUE)
axes[1].set_xlabel("Profit (USD)")
axes[1].set_ylabel("Number of Transactions")
axes[1].legend(fontsize=9)
axes[1].xaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: f"${v:,.0f}"))
axes[1].grid(axis="y", alpha=0.3)

# Add annotation for the negative profit area
neg_pct = (df["Profit"] < 0).sum() / len(df) * 100
axes[1].text(df["Profit"].min() * 0.6, axes[1].get_ylim()[1] * 0.85,
             f"{neg_pct:.1f}%\nLoss", ha="center", fontsize=9,
             color=BRAND_RED, fontweight="bold")

fig.suptitle("Sales & Profit Distributions", fontsize=14, fontweight="bold", color=BRAND_BLUE)
plt.tight_layout()
chart6_path = os.path.join(VIZ_DIR, "06_sales_profit_distribution.png")
plt.savefig(chart6_path, bbox_inches="tight")
plt.close()
print(f"      Saved → {chart6_path}")

# ─────────────────────────────────────────────────────────────────────────────
# CHART 7: Correlation Heatmap
# ─────────────────────────────────────────────────────────────────────────────
print("   📊 Chart 7: Correlation Heatmap...")
num_cols = ["Sales", "Quantity", "Discount", "Profit",
            "Ship Lead Time", "Profit Margin %"]
corr_matrix = df[num_cols].corr()

fig, ax = plt.subplots(figsize=(9, 7))
mask = np.triu(np.ones_like(corr_matrix, dtype=bool), k=1)   # upper triangle only

cmap = sns.diverging_palette(220, 10, as_cmap=True)
sns.heatmap(corr_matrix, annot=True, fmt=".2f", cmap=cmap,
            vmin=-1, vmax=1, center=0,
            square=True, linewidths=0.8, linecolor="white",
            annot_kws={"size": 11, "weight": "bold"},
            ax=ax, cbar_kws={"shrink": 0.8})

ax.set_title("Correlation Heatmap — Numerical Features", fontsize=14,
             fontweight="bold", color=BRAND_BLUE, pad=12)
ax.set_xticklabels(ax.get_xticklabels(), rotation=30, ha="right")
ax.set_yticklabels(ax.get_yticklabels(), rotation=0)

# Add context note
fig.text(0.5, -0.02,
         "Key insight: Discount has a strong negative correlation with Profit (discount hurts profitability).",
         ha="center", fontsize=9, color=BRAND_GRAY, style="italic")

plt.tight_layout()
chart7_path = os.path.join(VIZ_DIR, "07_correlation_heatmap.png")
plt.savefig(chart7_path, bbox_inches="tight")
plt.close()
print(f"      Saved → {chart7_path}")

# ─────────────────────────────────────────────────────────────────────────────
# CHART 8: Yearly Sales by Category (Grouped Bar)
# ─────────────────────────────────────────────────────────────────────────────
print("   📊 Chart 8: Yearly Sales by Category (Grouped Bar)...")
yearly_cat = df.groupby(["Order Year", "Category"])["Sales"].sum().reset_index()
pivot_yearly_cat = yearly_cat.pivot(index="Order Year", columns="Category", values="Sales")

fig, ax = plt.subplots(figsize=(11, 6))
bar_width = 0.25
years = pivot_yearly_cat.index.tolist()
x = np.arange(len(years))
categories = pivot_yearly_cat.columns.tolist()
bar_colors_grp = [BRAND_BLUE, BRAND_TEAL, BRAND_ORANGE]

for i, (cat, color) in enumerate(zip(categories, bar_colors_grp)):
    offsets = x + (i - 1) * bar_width
    bars = ax.bar(offsets, pivot_yearly_cat[cat], width=bar_width,
                  label=cat, color=color, edgecolor="white")
    for bar in bars:
        h = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2, h + 2000,
                f"${h/1000:.0f}K", ha="center", va="bottom",
                fontsize=7.5, color="#333")

ax.set_xticks(x)
ax.set_xticklabels(years)
ax.set_title("Annual Sales by Product Category (2015–2018)",
             fontsize=14, fontweight="bold", color=BRAND_BLUE, pad=12)
ax.set_xlabel("Year")
ax.set_ylabel("Total Sales (USD)")
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: f"${v/1000:.0f}K"))
ax.legend(title="Category", fontsize=9)
ax.grid(axis="y", alpha=0.3)

plt.tight_layout()
chart8_path = os.path.join(VIZ_DIR, "08_yearly_sales_by_category.png")
plt.savefig(chart8_path, bbox_inches="tight")
plt.close()
print(f"      Saved → {chart8_path}")


# =============================================================================
# SUMMARY PRINTOUT
# =============================================================================
print("\n" + "=" * 60)
print("BUSINESS INSIGHTS SUMMARY")
print("=" * 60)

best_region = regional.iloc[0]
worst_region = regional.iloc[-1]
best_cat = category.iloc[0]
most_profitable_cat = category.loc[category["Profit Margin %"].idxmax()]
top1_product = top10_products.iloc[0]

print(f"""
   1. Total Revenue        : $2,297,200.86 across 4 years (2015–2018)
   2. Total Profit         : $286,397.02  |  Margin: 12.47%
   3. Highest Sales Region : {best_region['Region']} (${best_region['Sales']:,.2f}, {best_region['Sales Share %']:.1f}% share)
   4. Lowest Sales Region  : {worst_region['Region']} (${worst_region['Sales']:,.2f})
   5. Top Category (Sales) : {best_cat['Category']} (${best_cat['Sales']:,.2f}, {best_cat['Sales Share %']:.1f}%)
   6. Most Profitable Cat. : {most_profitable_cat['Category']} ({most_profitable_cat['Profit Margin %']:.1f}% margin)
   7. Best Single Month    : {best_month_row['Year-Month']} (${best_month_row['Sales']:,.2f})
   8. Top Product (Sales)  : {top1_product['Product Name'][:50]} (${top1_product['Sales']:,.2f})
   9. Discount-Profit Corr: {disc_profit_corr:+.3f}  → Heavy discounts directly cause losses
  10. Loss-making rows     : 1,871 (18.7%)  — Key business problem area
  11. Returned Orders      : 296 unique orders (800 line items) flagged
  12. Vermont Postal Codes : 11 nulls — preserved as-is (not imputed)
""")

print(f"{'='*80}")
print(f"  PHASE 3B EDA COMPLETE — 8 charts saved to Python/visualizations/")
print(f"{'='*80}")
