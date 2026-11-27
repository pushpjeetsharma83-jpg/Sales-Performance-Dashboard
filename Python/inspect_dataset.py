"""
==============================================================================
 PHASE 2: Dataset Inspection Script
 Project: Sales Performance Dashboard
 File:    inspect_dataset.py
 Purpose: Thoroughly inspect the raw Superstore dataset without modifying it.
          Outputs a full profile of rows, columns, data types, missing values,
          duplicates, unique counts, and sample values.
==============================================================================
"""

import pandas as pd
import numpy as np
import os

# ─── 1. CONFIGURATION ────────────────────────────────────────────────────────
RAW_FILE = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "Dataset", "raw", "Sample_Superstore.csv"
)

print("=" * 80)
print("  SALES PERFORMANCE DASHBOARD — PHASE 2: DATASET INSPECTION")
print("=" * 80)

# ─── 2. LOAD THE RAW CSV ─────────────────────────────────────────────────────
print(f"\n📂 Loading dataset from: {RAW_FILE}")
df = pd.read_csv(RAW_FILE, encoding="utf-8")

# ─── 3. BASIC SHAPE ──────────────────────────────────────────────────────────
print(f"\n{'─'*60}")
print("3. DATASET SHAPE")
print(f"{'─'*60}")
print(f"   Total Rows    : {df.shape[0]:,}")
print(f"   Total Columns : {df.shape[1]}")
print(f"   Memory Usage  : {df.memory_usage(deep=True).sum() / (1024**2):.2f} MB")

# ─── 4. COLUMN NAMES ─────────────────────────────────────────────────────────
print(f"\n{'─'*60}")
print("4. ALL COLUMN NAMES")
print(f"{'─'*60}")
for i, col in enumerate(df.columns, 1):
    print(f"   {i:>2}. {col}")

# ─── 5. DATA TYPES ───────────────────────────────────────────────────────────
print(f"\n{'─'*60}")
print("5. DATA TYPES")
print(f"{'─'*60}")
for col in df.columns:
    print(f"   {col:<25} {str(df[col].dtype):<15}")

# ─── 6. FIRST 5 ROWS ─────────────────────────────────────────────────────────
print(f"\n{'─'*60}")
print("6. FIRST 5 ROWS (head)")
print(f"{'─'*60}")
print(df.head().to_string(index=False))

# ─── 7. LAST 5 ROWS ──────────────────────────────────────────────────────────
print(f"\n{'─'*60}")
print("7. LAST 5 ROWS (tail)")
print(f"{'─'*60}")
print(df.tail().to_string(index=False))

# ─── 8. MISSING VALUES ───────────────────────────────────────────────────────
print(f"\n{'─'*60}")
print("8. MISSING VALUES PER COLUMN")
print(f"{'─'*60}")
missing = df.isnull().sum()
missing_pct = (df.isnull().sum() / len(df) * 100).round(2)
for col in df.columns:
    indicator = "⚠️" if missing[col] > 0 else "✅"
    print(f"   {indicator} {col:<25} {missing[col]:>6}  ({missing_pct[col]:.2f}%)")
print(f"\n   Total cells with missing values: {df.isnull().sum().sum()}")

# ─── 9. DUPLICATE ROWS ───────────────────────────────────────────────────────
print(f"\n{'─'*60}")
print("9. DUPLICATE ROWS ANALYSIS")
print(f"{'─'*60}")
total_dups = df.duplicated().sum()
print(f"   Exact duplicate rows: {total_dups}")
if total_dups > 0:
    print("   First 5 duplicate rows:")
    print(df[df.duplicated(keep='first')].head().to_string())

# Check for duplicate Row IDs (should be unique)
if 'Row ID' in df.columns:
    dup_rowid = df['Row ID'].duplicated().sum()
    print(f"   Duplicate 'Row ID' values: {dup_rowid}")

# Check for duplicate Order IDs (can legitimately repeat — multi-item orders)
if 'Order ID' in df.columns:
    unique_orders = df['Order ID'].nunique()
    print(f"   Unique 'Order ID' values: {unique_orders:,} (out of {len(df):,} rows)")

# ─── 10. UNIQUE VALUE COUNTS ─────────────────────────────────────────────────
print(f"\n{'─'*60}")
print("10. UNIQUE VALUE COUNTS PER COLUMN")
print(f"{'─'*60}")
for col in df.columns:
    print(f"   {col:<25} {df[col].nunique():>8} unique values")

# ─── 11. STATISTICAL SUMMARY — NUMERIC COLUMNS ──────────────────────────────
print(f"\n{'─'*60}")
print("11. STATISTICAL SUMMARY — NUMERIC COLUMNS")
print(f"{'─'*60}")
print(df.describe().to_string())

# ─── 12. CATEGORICAL COLUMN VALUE DISTRIBUTION ──────────────────────────────
print(f"\n{'─'*60}")
print("12. CATEGORICAL COLUMN DISTRIBUTIONS")
print(f"{'─'*60}")
cat_cols = ['Ship Mode', 'Segment', 'Country', 'Region', 'Category', 'Sub-Category']
for col in cat_cols:
    if col in df.columns:
        print(f"\n   📊 {col}:")
        vc = df[col].value_counts()
        for val, cnt in vc.items():
            pct = cnt / len(df) * 100
            print(f"      {val:<30} {cnt:>6} ({pct:5.1f}%)")

# ─── 13. DATE RANGE ANALYSIS ─────────────────────────────────────────────────
print(f"\n{'─'*60}")
print("13. DATE RANGE ANALYSIS")
print(f"{'─'*60}")
for date_col in ['Order Date', 'Ship Date']:
    if date_col in df.columns:
        dates = pd.to_datetime(df[date_col], format='mixed', dayfirst=False)
        print(f"   {date_col}:")
        print(f"      Earliest : {dates.min()}")
        print(f"      Latest   : {dates.max()}")
        print(f"      Span     : {(dates.max() - dates.min()).days} days")
        invalid_count = pd.to_datetime(df[date_col], errors='coerce', format='mixed').isnull().sum()
        invalid_original = df[date_col].isnull().sum()
        unparseable = invalid_count - invalid_original
        print(f"      Unparseable dates: {unparseable}")

# ─── 14. NEGATIVE / ZERO VALUE CHECK (Business Anomalies) ────────────────────
print(f"\n{'─'*60}")
print("14. NEGATIVE & ZERO VALUE CHECK")
print(f"{'─'*60}")
for col in ['Sales', 'Quantity', 'Discount', 'Profit']:
    if col in df.columns:
        neg = (df[col] < 0).sum()
        zero = (df[col] == 0).sum()
        print(f"   {col:<15}  Negative: {neg:>5}   Zero: {zero:>5}")

# ─── 15. POSTAL CODE CHECK ───────────────────────────────────────────────────
print(f"\n{'─'*60}")
print("15. POSTAL CODE DATA TYPE CHECK")
print(f"{'─'*60}")
if 'Postal Code' in df.columns:
    print(f"   Current dtype: {df['Postal Code'].dtype}")
    print(f"   Null count   : {df['Postal Code'].isnull().sum()}")
    print(f"   Sample values: {df['Postal Code'].dropna().head(10).tolist()}")

# ─── 16. COLUMN MAPPING TO PROJECT REQUIREMENTS ──────────────────────────────
print(f"\n{'─'*60}")
print("16. COLUMN MAPPING — PROJECT REQUIREMENTS vs ACTUAL DATA")
print(f"{'─'*60}")
required = {
    'Order ID':       'Order ID',
    'Order Date':     'Order Date',
    'Product ID':     'Product ID',
    'Product Name':   'Product Name',
    'Category':       'Category',
    'Sales Amount':   'Sales',
    'Quantity':       'Quantity',
    'Region':         'Region',
    'Customer ID':    'Customer ID',
    'Customer Name':  'Customer Name',
    'Discount':       'Discount',
    'Profit':         'Profit',
}
for req, actual in required.items():
    status = "✅ FOUND" if actual in df.columns else "❌ MISSING"
    print(f"   {req:<20} → {actual:<20} {status}")

bonus = ['Row ID', 'Ship Date', 'Ship Mode', 'Segment', 'Country', 'City', 'State', 'Postal Code', 'Sub-Category']
print(f"\n   BONUS COLUMNS (Extra value for the project):")
for b in bonus:
    status = "✅ FOUND" if b in df.columns else "❌ MISSING"
    print(f"   {b:<20} {status}")

print(f"\n{'='*80}")
print("  INSPECTION COMPLETE — Dataset is ready for Phase 3 (Cleaning & EDA)")
print(f"{'='*80}")
