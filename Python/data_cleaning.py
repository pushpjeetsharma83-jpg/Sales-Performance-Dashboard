"""
==============================================================================
 PHASE 3A: Data Cleaning Script
 Project : Sales Performance Dashboard
 File    : data_cleaning.py
 Purpose : Separate the multi-section CSV into clean tables, fix data types,
           handle missing values, and export a production-ready dataset.
 Author  : Sales Performance Dashboard Project
==============================================================================

HOW THIS SCRIPT WORKS (for beginners):
--------------------------------------
The raw CSV from Kaggle has 3 tables embedded in one file:
  - Rows 0–9993  → Orders (the main sales data we need)
  - Rows 9994–9998 → People (regional managers)
  - Rows 9999–10799 → Returns (returned order IDs)

This script:
  1. Loads the raw CSV.
  2. Extracts only the 9,994 valid transaction rows.
  3. Parses the People and Returns tables separately.
  4. Fixes data types (dates, integers, postal codes).
  5. Flags returned orders by joining with the Returns table.
  6. Validates data quality.
  7. Exports cleaned data to Dataset/processed/.
"""

# ─── IMPORTS ──────────────────────────────────────────────────────────────────
import pandas as pd
import numpy as np
import os
import sys

# ─── FILE PATHS ───────────────────────────────────────────────────────────────
# Get the project root directory (one level up from Python/)
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW_FILE     = os.path.join(PROJECT_ROOT, "Dataset", "raw", "Sample_Superstore.csv")
OUTPUT_DIR   = os.path.join(PROJECT_ROOT, "Dataset", "processed")

# Ensure output directory exists
os.makedirs(OUTPUT_DIR, exist_ok=True)

print("=" * 80)
print("  PHASE 3A: DATA CLEANING")
print("=" * 80)


# =============================================================================
# STEP 1: LOAD THE RAW CSV
# =============================================================================
print("\n📂 STEP 1: Loading raw dataset...")
df_raw = pd.read_csv(RAW_FILE, encoding="utf-8")
print(f"   Raw CSV loaded: {df_raw.shape[0]:,} rows × {df_raw.shape[1]} columns")


# =============================================================================
# STEP 2: SEPARATE THE THREE EMBEDDED TABLES
# =============================================================================
print("\n📂 STEP 2: Separating multi-section CSV...")

# --- 2a. ORDERS TABLE (rows 0 to 9993 → 9,994 records) ---
# These are the genuine transaction records.
df_orders = df_raw.iloc[0:9994].copy()
print(f"   ✅ Orders table extracted: {len(df_orders):,} rows")

# --- 2b. PEOPLE TABLE (rows 9994 to 9998) ---
# Row 9994 is the header ("Person", "Region"), rows 9995-9998 are data.
df_people = pd.DataFrame({
    "Person": df_raw.iloc[9995:9999]["Row ID"].values,
    "Region": df_raw.iloc[9995:9999]["Order ID"].values
})
print(f"   ✅ People table extracted: {len(df_people)} rows")
print(f"      Regional Managers: {df_people['Person'].tolist()}")

# --- 2c. RETURNS TABLE (rows 9999 onward) ---
# Row 9999 is the header ("Returned", "Order ID"), rows 10000+ are data.
df_returns = pd.DataFrame({
    "Returned": df_raw.iloc[10000:]["Row ID"].values,
    "Order ID": df_raw.iloc[10000:]["Order ID"].values
})
print(f"   ✅ Returns table extracted: {len(df_returns):,} rows")
print(f"      Unique returned Order IDs: {df_returns['Order ID'].nunique()}")


# =============================================================================
# STEP 3: FIX DATA TYPES
# =============================================================================
print("\n🔧 STEP 3: Fixing data types...")

# --- 3a. Convert Row ID from string to integer ---
df_orders["Row ID"] = df_orders["Row ID"].astype(int)
print("   ✅ Row ID → int")

# --- 3b. Convert Order Date and Ship Date from string to datetime ---
df_orders["Order Date"] = pd.to_datetime(df_orders["Order Date"], format="mixed")
df_orders["Ship Date"]  = pd.to_datetime(df_orders["Ship Date"],  format="mixed")
print("   ✅ Order Date → datetime")
print("   ✅ Ship Date  → datetime")

# --- 3c. Convert Quantity from float to integer ---
# Quantity values are whole numbers (1, 2, 3...) but stored as float due to
# how pandas reads the CSV when other sections have NaN values.
df_orders["Quantity"] = df_orders["Quantity"].astype(int)
print("   ✅ Quantity → int")

# --- 3d. Handle Postal Code ---
# 11 rows from Vermont have null Postal Code.
# We will NOT invent values. Instead, we fill them with 0 (or leave as NaN)
# and document the issue. For database purposes, we'll use a nullable int.
null_postal = df_orders["Postal Code"].isna().sum()
print(f"   ⚠️  Postal Code: {null_postal} null values (Vermont)")

# Convert non-null values to integer, keep NaN as NaN
# Using pandas nullable integer type (Int64) which supports NaN
df_orders["Postal Code"] = df_orders["Postal Code"].astype("Int64")
print("   ✅ Postal Code → Int64 (nullable integer)")

# --- 3e. Verify Sales, Discount, Profit remain as float64 ---
for col in ["Sales", "Discount", "Profit"]:
    assert df_orders[col].dtype == np.float64, f"{col} is not float64!"
print("   ✅ Sales, Discount, Profit → float64 (confirmed)")


# =============================================================================
# STEP 4: ADD DERIVED COLUMNS FOR ANALYSIS
# =============================================================================
print("\n📊 STEP 4: Creating derived columns...")

# --- 4a. Extract Year and Month from Order Date ---
df_orders["Order Year"]  = df_orders["Order Date"].dt.year
df_orders["Order Month"] = df_orders["Order Date"].dt.month
df_orders["Year-Month"]  = df_orders["Order Date"].dt.to_period("M").astype(str)
print("   ✅ Order Year, Order Month, Year-Month extracted")

# --- 4b. Calculate Shipping Lead Time (days between order and ship) ---
df_orders["Ship Lead Time"] = (df_orders["Ship Date"] - df_orders["Order Date"]).dt.days
print("   ✅ Ship Lead Time (days) calculated")

# --- 4c. Flag Returned Orders ---
# Join with the Returns table to identify which orders were returned.
returned_order_ids = set(df_returns["Order ID"].unique())
df_orders["Is Returned"] = df_orders["Order ID"].isin(returned_order_ids).astype(int)
returned_count = df_orders["Is Returned"].sum()
print(f"   ✅ Is Returned flag added ({returned_count:,} line items in returned orders)")

# --- 4d. Profit Margin percentage per line item ---
# Profit Margin = (Profit / Sales) * 100
# Avoid division by zero (Sales is always > 0 in this dataset, but be safe)
df_orders["Profit Margin %"] = np.where(
    df_orders["Sales"] > 0,
    (df_orders["Profit"] / df_orders["Sales"]) * 100,
    0.0
)
df_orders["Profit Margin %"] = df_orders["Profit Margin %"].round(2)
print("   ✅ Profit Margin % calculated per line item")


# =============================================================================
# STEP 5: DATA QUALITY VALIDATION
# =============================================================================
print("\n🔍 STEP 5: Data quality validation...")

# --- 5a. Check for duplicate rows ---
dup_count = df_orders.duplicated(subset=[
    "Order ID", "Product ID", "Customer ID", "Sales", "Quantity"
]).sum()
print(f"   Duplicate rows (by Order+Product+Customer+Sales+Qty): {dup_count}")

# --- 5b. Null check on critical columns ---
critical_cols = ["Order ID", "Order Date", "Customer ID", "Product ID",
                 "Category", "Sales", "Quantity", "Region", "Profit"]
for col in critical_cols:
    nulls = df_orders[col].isna().sum()
    status = "✅ OK" if nulls == 0 else f"⚠️  {nulls} nulls"
    print(f"   {col:<20} {status}")

# --- 5c. Validate no negative Sales ---
neg_sales = (df_orders["Sales"] < 0).sum()
print(f"   Negative Sales values: {neg_sales} {'✅' if neg_sales == 0 else '⚠️'}")

# --- 5d. Validate no zero Quantity ---
zero_qty = (df_orders["Quantity"] <= 0).sum()
print(f"   Zero/Negative Quantity: {zero_qty} {'✅' if zero_qty == 0 else '⚠️'}")

# --- 5e. Negative Profit (expected — these are legitimate) ---
neg_profit = (df_orders["Profit"] < 0).sum()
print(f"   Negative Profit rows:  {neg_profit:,} (legitimate losses — PRESERVED ✅)")

# --- 5f. Date sanity check: Ship Date should be >= Order Date ---
bad_dates = (df_orders["Ship Date"] < df_orders["Order Date"]).sum()
print(f"   Ship Date before Order Date: {bad_dates} {'✅' if bad_dates == 0 else '⚠️'}")

# --- 5g. Discount range check (should be 0.0 to 1.0) ---
disc_min = df_orders["Discount"].min()
disc_max = df_orders["Discount"].max()
print(f"   Discount range: {disc_min:.2f} to {disc_max:.2f} {'✅' if disc_min >= 0 and disc_max <= 1 else '⚠️'}")


# =============================================================================
# STEP 6: RECONCILIATION WITH PHASE 2 BENCHMARKS
# =============================================================================
print("\n📋 STEP 6: Reconciliation with Phase 2 benchmarks...")

benchmarks = {
    "Total Rows":          (len(df_orders), 9994),
    "Total Sales":         (round(df_orders["Sales"].sum(), 2), 2297200.86),
    "Total Profit":        (round(df_orders["Profit"].sum(), 2), 286397.02),
    "Total Quantity":      (int(df_orders["Quantity"].sum()), 37873),
    "Unique Orders":       (df_orders["Order ID"].nunique(), 5009),
    "Unique Customers":    (df_orders["Customer ID"].nunique(), 793),
    "Unique Products":     (df_orders["Product ID"].nunique(), 1862),
}

all_match = True
for name, (actual, expected) in benchmarks.items():
    match = actual == expected
    icon = "✅" if match else "❌"
    print(f"   {icon} {name:<20} Actual: {actual:>15,}   Expected: {expected:>15,}")
    if not match:
        all_match = False

if all_match:
    print("\n   🎯 ALL BENCHMARKS MATCH — Data integrity confirmed!")
else:
    print("\n   ⚠️  SOME BENCHMARKS DO NOT MATCH — Review required!")


# =============================================================================
# STEP 7: EXPORT CLEANED DATA
# =============================================================================
print("\n💾 STEP 7: Exporting cleaned data...")

# --- 7a. Main cleaned transaction data ---
cleaned_path = os.path.join(OUTPUT_DIR, "cleaned_sales.csv")
df_orders.to_csv(cleaned_path, index=False)
print(f"   ✅ Cleaned sales data → {cleaned_path}")
print(f"      Shape: {df_orders.shape[0]:,} rows × {df_orders.shape[1]} columns")

# --- 7b. People reference table ---
people_path = os.path.join(OUTPUT_DIR, "people.csv")
df_people.to_csv(people_path, index=False)
print(f"   ✅ People table → {people_path}")

# --- 7c. Returns reference table ---
returns_path = os.path.join(OUTPUT_DIR, "returns.csv")
df_returns.to_csv(returns_path, index=False)
print(f"   ✅ Returns table → {returns_path}")


# =============================================================================
# STEP 8: FINAL COLUMN LISTING
# =============================================================================
print(f"\n{'─'*60}")
print("FINAL CLEANED DATASET SCHEMA")
print(f"{'─'*60}")
print(f"{'Column':<25} {'Dtype':<15} {'Non-Null':>10} {'Null':>6}")
print(f"{'─'*25} {'─'*15} {'─'*10} {'─'*6}")
for col in df_orders.columns:
    non_null = df_orders[col].notna().sum()
    null_ct  = df_orders[col].isna().sum()
    dtype    = str(df_orders[col].dtype)
    print(f"{col:<25} {dtype:<15} {non_null:>10,} {null_ct:>6}")

print(f"\n{'='*80}")
print("  DATA CLEANING COMPLETE — Ready for EDA (Phase 3B)")
print(f"{'='*80}")
