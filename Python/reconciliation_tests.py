"""
==============================================================================
 PHASE 7: Automated Testing & Cross-Layer Reconciliation Script
 Project : Sales Performance Dashboard
 File    : reconciliation_tests.py
 Purpose : Execute deterministic data quality, referential integrity, and
           benchmark reconciliation tests across Raw CSV, Cleaned CSV,
           Oracle SQL scripts, and Power BI DAX definitions.
==============================================================================
"""

import os
import re
import pandas as pd

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW_CSV      = os.path.join(PROJECT_ROOT, "Dataset", "raw", "Sample_Superstore.csv")
CLEANED_CSV  = os.path.join(PROJECT_ROOT, "Dataset", "processed", "cleaned_sales.csv")
SQL_DDL      = os.path.join(PROJECT_ROOT, "SQL", "01_create_tables.sql")
SQL_INSERTS  = os.path.join(PROJECT_ROOT, "SQL", "02_insert_data.sql")
DAX_FILE     = os.path.join(PROJECT_ROOT, "PowerBI", "dax_measures.txt")

EXPECTED_SALES  = 2297200.86
EXPECTED_PROFIT = 286397.02
EXPECTED_ORDERS = 5009
EXPECTED_QTY    = 37873
EXPECTED_ROWS   = 9994

results = []

def record(test_id, name, actual, expected, passed):
    status = "PASS" if passed else "FAIL"
    results.append((test_id, name, actual, expected, status))
    icon = "[PASS]" if passed else "[FAIL]"
    print(f"  {icon} {test_id:<7} {name:<42} Actual={actual} | Expected={expected}")

print("=" * 85)
print("  PHASE 7: AUTOMATED TESTING & RECONCILIATION SUITE")
print("=" * 85)

# Load datasets
df_raw_full = pd.read_csv(RAW_CSV, encoding="utf-8")
df_raw      = df_raw_full.iloc[0:9994].copy()
df_clean    = pd.read_csv(CLEANED_CSV, parse_dates=["Order Date", "Ship Date"])

# ── 1. RAW vs CLEANED BENCHMARK RECONCILIATION ───────────────────────────────
print("\n1. Raw vs Cleaned Benchmark Reconciliation:")
raw_sales  = round(df_raw["Sales"].astype(float).sum(), 2)
raw_profit = round(df_raw["Profit"].astype(float).sum(), 2)
cln_sales  = round(df_clean["Sales"].sum(), 2)
cln_profit = round(df_clean["Profit"].sum(), 2)
cln_orders = int(df_clean["Order ID"].nunique())
cln_qty    = int(df_clean["Quantity"].sum())

record("TC-01", "Total Row Count", len(df_clean), EXPECTED_ROWS, len(df_clean) == EXPECTED_ROWS)
record("TC-02", "Total Sales Reconciliation ($)", cln_sales, EXPECTED_SALES,
       abs(cln_sales - EXPECTED_SALES) <= 0.01 and abs(raw_sales - cln_sales) <= 0.01)
record("TC-03", "Total Profit Reconciliation ($)", cln_profit, EXPECTED_PROFIT,
       abs(cln_profit - EXPECTED_PROFIT) <= 0.01 and abs(raw_profit - cln_profit) <= 0.01)
record("TC-04", "Unique Orders Count", cln_orders, EXPECTED_ORDERS, cln_orders == EXPECTED_ORDERS)
record("TC-05", "Total Quantity Sold", cln_qty, EXPECTED_QTY, cln_qty == EXPECTED_QTY)

# ── 2. DATA QUALITY & ANOMALY TESTS ──────────────────────────────────────────
print("\n2. Data Quality & Business Rule Tests:")
exact_dups = int(df_clean.duplicated().sum())
comp_dups  = int(df_clean.duplicated(subset=["Order ID", "Product ID", "Customer ID", "Sales", "Quantity"]).sum())
core_nulls = int(df_clean.drop(columns=["Postal Code"]).isna().sum().sum())
zip_nulls  = int(df_clean["Postal Code"].isna().sum())
bad_dates  = int((df_clean["Ship Date"] < df_clean["Order Date"]).sum())
neg_sales  = int((df_clean["Sales"] <= 0).sum())
zero_qty   = int((df_clean["Quantity"] <= 0).sum())
neg_profit = int((df_clean["Profit"] < 0).sum())
regions    = sorted(df_clean["Region"].unique().tolist())
categories = sorted(df_clean["Category"].unique().tolist())

record("TC-06", "Exact Duplicate Rows", exact_dups, 0, exact_dups == 0)
record("TC-07", "Core 26 Columns Null Count", core_nulls, 0, core_nulls == 0)
record("TC-08", "Vermont Postal Code Nulls (Documented)", zip_nulls, 11, zip_nulls == 11)
record("TC-09", "Invalid Ship Date (< Order Date)", bad_dates, 0, bad_dates == 0)
record("TC-10", "Non-Positive Sales Count", neg_sales, 0, neg_sales == 0)
record("TC-11", "Zero/Negative Quantity Count", zero_qty, 0, zero_qty == 0)
record("TC-12", "Preserved Negative Profit Rows", neg_profit, 1871, neg_profit == 1871)
record("TC-13", "Valid Region Values", len(regions), 4,
       regions == ["Central", "East", "South", "West"])
record("TC-14", "Valid Category Values", len(categories), 3,
       categories == ["Furniture", "Office Supplies", "Technology"])

# ── 3. TOP 10 PRODUCTS & MONTHLY TREND ACCURACY ──────────────────────────────
print("\n3. Analytical Accuracy Checks:")
top10 = df_clean.groupby("Product Name")["Sales"].sum().sort_values(ascending=False).head(10)
monthly = df_clean.groupby("Year-Month")["Sales"].sum()
best_month = monthly.idxmax()
best_month_val = round(float(monthly.max()), 2)

record("TC-15", "Top #1 Product (Canon Copier Sales)", round(float(top10.iloc[0]), 2), 61599.82,
       abs(top10.iloc[0] - 61599.82) < 0.05)
record("TC-16", "Monthly Trend Count & Peak Month", f"{len(monthly)}m / {best_month}", "48m / 2018-11",
       len(monthly) == 48 and best_month == "2018-11" and abs(best_month_val - 118447.82) < 0.05)

# ── 4. SQL INSERT STATEMENT & DAX REFERENTIAL CONSISTENCY ────────────────────
print("\n4. SQL Insert & Power BI DAX Consistency Checks:")
with open(SQL_INSERTS, "r", encoding="utf-8") as f:
    sql_text = f.read()

fact_inserts = len(re.findall(r"^INSERT INTO FACT_SALES ", sql_text, flags=re.MULTILINE))
cust_inserts = len(re.findall(r"^INSERT INTO DIM_CUSTOMER ", sql_text, flags=re.MULTILINE))
prod_inserts = len(re.findall(r"^INSERT INTO DIM_PRODUCT ", sql_text, flags=re.MULTILINE))
loc_inserts  = len(re.findall(r"^INSERT INTO DIM_LOCATION ", sql_text, flags=re.MULTILINE))
date_inserts = len(re.findall(r"^INSERT INTO DIM_DATE ", sql_text, flags=re.MULTILINE))
ship_inserts = len(re.findall(r"^INSERT INTO DIM_SHIP_MODE ", sql_text, flags=re.MULTILINE))

record("TC-17", "SQL FACT_SALES INSERT Count", fact_inserts, 9994, fact_inserts == 9994)
record("TC-18", "SQL Dimension INSERT Counts",
       f"C={cust_inserts},P={prod_inserts},L={loc_inserts},D={date_inserts},S={ship_inserts}",
       "C=793,P=1862,L=604,D=1433,S=4",
       (cust_inserts, prod_inserts, loc_inserts, date_inserts, ship_inserts) == (793, 1862, 604, 1433, 4))

with open(DAX_FILE, "r", encoding="utf-8") as f:
    dax_text = f.read()

required_measures = [
    "Total Sales =", "Total Profit =", "Profit Margin % =",
    "Total Orders =", "Average Order Value =", "Total Quantity =",
    "Sales Growth YoY % =", "Sales by Region Share % ="
]
missing_measures = [m.replace(" =", "") for m in required_measures if m not in dax_text]
record("TC-19", "Required DAX Measures Present", len(required_measures) - len(missing_measures),
       len(required_measures), len(missing_measures) == 0)

# Summary
passed_ct = sum(1 for r in results if r[4] == "PASS")
total_ct  = len(results)
print("\n" + "=" * 85)
print(f"  RECONCILIATION SUMMARY: {passed_ct}/{total_ct} AUTOMATED TESTS PASSED")
print(f"  Note: Composite-key near-duplicate check (Order+Product+Customer+Sales+Qty): {comp_dups} row (documented).")
print("=" * 85)
