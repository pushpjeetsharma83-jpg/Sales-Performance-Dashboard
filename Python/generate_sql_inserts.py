"""
==============================================================================
 FILE    : generate_sql_inserts.py
 PROJECT : Sales Performance Dashboard
 PURPOSE : Read the cleaned_sales.csv and generate Oracle-compatible
           INSERT statements for all 5 tables in the Star Schema.
           Output file: SQL/02_insert_data.sql

 WHY A PYTHON SCRIPT? (Beginner explanation)
 --------------------------------------------
 The cleaned CSV has 9,994 rows. Writing 9,994 INSERT statements by hand
 is impossible. This script automates that work in seconds.
 Oracle's SQL*Loader is another method, but this approach works in any
 Oracle environment without extra configuration.

 HOW TO RUN:
   python Python/generate_sql_inserts.py

 Then execute the generated SQL/02_insert_data.sql in Oracle SQL Developer.
==============================================================================
"""

import pandas as pd
import numpy as np
import os

# ─── Paths ────────────────────────────────────────────────────────────────────
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLEANED_FILE = os.path.join(PROJECT_ROOT, "Dataset", "processed", "cleaned_sales.csv")
OUTPUT_FILE  = os.path.join(PROJECT_ROOT, "SQL", "02_insert_data.sql")

print("=" * 70)
print("  Generating Oracle INSERT statements from cleaned_sales.csv")
print("=" * 70)

# ─── Load cleaned data ────────────────────────────────────────────────────────
df = pd.read_csv(CLEANED_FILE, parse_dates=["Order Date", "Ship Date"])
df["Postal Code"] = df["Postal Code"].astype("Int64")
print(f"  Loaded: {len(df):,} rows × {df.shape[1]} columns")

# ─── Helper: escape single quotes in strings for Oracle SQL ──────────────────
def esc(val):
    """Escape a string value for Oracle: replace ' with '' """
    if val is None or (isinstance(val, float) and np.isnan(val)):
        return "NULL"
    return "'" + str(val).replace("'", "''") + "'"

def num(val, decimals=4):
    """Format a numeric value; return NULL if missing."""
    if val is None or (isinstance(val, float) and np.isnan(val)):
        return "NULL"
    return f"{round(float(val), decimals)}"

def date_to_key(d):
    """Convert a date to YYYYMMDD integer key."""
    return int(d.strftime("%Y%m%d"))

def oracle_date(d):
    """Format a date for Oracle: TO_DATE('DD-MON-YYYY','DD-MON-YYYY')"""
    return f"TO_DATE('{d.strftime('%d-%b-%Y').upper()}','DD-MON-YYYY')"

# =============================================================================
# STEP 1 — Build lookup dictionaries (dimensions)
# =============================================================================

# ─── DIM_SHIP_MODE (4 static rows) ───────────────────────────────────────────
ship_modes = ["First Class", "Same Day", "Second Class", "Standard Class"]
ship_mode_map = {sm: i+1 for i, sm in enumerate(ship_modes)}

# ─── DIM_CUSTOMER ─────────────────────────────────────────────────────────────
customers_df = df[["Customer ID","Customer Name","Segment"]].drop_duplicates("Customer ID").reset_index(drop=True)
customers_df["CUSTOMER_KEY"] = customers_df.index + 1
customer_map = dict(zip(customers_df["Customer ID"], customers_df["CUSTOMER_KEY"]))

# ─── DIM_PRODUCT ──────────────────────────────────────────────────────────────
products_df = df[["Product ID","Product Name","Category","Sub-Category"]].drop_duplicates("Product ID").reset_index(drop=True)
products_df["PRODUCT_KEY"] = products_df.index + 1
product_map = dict(zip(products_df["Product ID"], products_df["PRODUCT_KEY"]))

# ─── DIM_LOCATION ─────────────────────────────────────────────────────────────
# Unique by city + state (some cities share names across states)
loc_cols = ["Region","Country","State","City","Postal Code"]
locations_df = df[loc_cols].drop_duplicates(subset=["City","State"]).reset_index(drop=True)
locations_df["LOCATION_KEY"] = locations_df.index + 1
location_map = {(r["City"], r["State"]): r["LOCATION_KEY"] for _, r in locations_df.iterrows()}

# ─── DIM_DATE (unique order + ship dates) ─────────────────────────────────────
all_dates = pd.concat([df["Order Date"], df["Ship Date"]]).dropna().drop_duplicates().reset_index(drop=True)
month_names = {1:"January",2:"February",3:"March",4:"April",5:"May",6:"June",
               7:"July",8:"August",9:"September",10:"October",11:"November",12:"December"}
day_names   = {0:"Monday",1:"Tuesday",2:"Wednesday",3:"Thursday",4:"Friday",5:"Saturday",6:"Sunday"}

dates_records = []
for d in all_dates:
    dates_records.append({
        "DATE_KEY":     date_to_key(d),
        "FULL_DATE":    d,
        "DAY_OF_MONTH": d.day,
        "MONTH_NUM":    d.month,
        "MONTH_NAME":   month_names[d.month],
        "QUARTER":      (d.month - 1) // 3 + 1,
        "YEAR":         d.year,
        "DAY_OF_WEEK":  d.weekday(),           # 0=Mon…6=Sun
        "DAY_NAME":     day_names[d.weekday()],
        "IS_WEEKEND":   1 if d.weekday() >= 5 else 0,
        "YEAR_MONTH":   d.strftime("%Y-%m"),
    })
dates_df = pd.DataFrame(dates_records).drop_duplicates("DATE_KEY").sort_values("DATE_KEY")
print(f"  Dimension sizes: Dates={len(dates_df)}, Customers={len(customers_df)}, "
      f"Products={len(products_df)}, Locations={len(locations_df)}, ShipModes=4")

# =============================================================================
# STEP 2 — Write SQL file
# =============================================================================
lines = []

lines.append("-- =============================================================================")
lines.append("--  FILE    : 02_insert_data.sql")
lines.append("--  PROJECT : Sales Performance Dashboard")
lines.append("--  PURPOSE : Populate the Star Schema tables from the Superstore dataset.")
lines.append("--  ROWS    : DIM_DATE(~1600), DIM_CUSTOMER(793), DIM_PRODUCT(1862),")
lines.append("--            DIM_LOCATION(604), DIM_SHIP_MODE(4), FACT_SALES(9994)")
lines.append("--")
lines.append("--  HOW TO RUN:")
lines.append("--  1. Run 01_create_tables.sql FIRST.")
lines.append("--  2. Open this file in Oracle SQL Developer.")
lines.append("--  3. Click Run Script (F5).")
lines.append("--  4. After completion, run 05_validation_queries.sql to verify totals.")
lines.append("--  GENERATED BY: Python/generate_sql_inserts.py")
lines.append("-- =============================================================================")
lines.append("")
lines.append("SET DEFINE OFF;")          # Disable substitution variable prompts
lines.append("ALTER SESSION SET NLS_DATE_FORMAT = 'DD-MON-YYYY';")
lines.append("")

# ─── DIM_SHIP_MODE ────────────────────────────────────────────────────────────
lines.append("-- ─── DIM_SHIP_MODE (4 rows) ───────────────────────────────────────────────")
for sm, key in ship_mode_map.items():
    lines.append(f"INSERT INTO DIM_SHIP_MODE (SHIP_MODE_KEY, SHIP_MODE_NAME) VALUES ({key}, {esc(sm)});")
lines.append("COMMIT;")
lines.append(f"PROMPT DIM_SHIP_MODE loaded: 4 rows")
lines.append("")

# ─── DIM_DATE ─────────────────────────────────────────────────────────────────
lines.append(f"-- ─── DIM_DATE ({len(dates_df)} rows) ─────────────────────────────────────────────────")
for _, row in dates_df.iterrows():
    lines.append(
        f"INSERT INTO DIM_DATE (DATE_KEY,FULL_DATE,DAY_OF_MONTH,MONTH_NUM,MONTH_NAME,"
        f"QUARTER,YEAR,DAY_OF_WEEK,DAY_NAME,IS_WEEKEND,YEAR_MONTH) VALUES ("
        f"{int(row['DATE_KEY'])},{oracle_date(row['FULL_DATE'])},{int(row['DAY_OF_MONTH'])},"
        f"{int(row['MONTH_NUM'])},{esc(row['MONTH_NAME'])},{int(row['QUARTER'])},"
        f"{int(row['YEAR'])},{int(row['DAY_OF_WEEK'])},{esc(row['DAY_NAME'])},"
        f"{int(row['IS_WEEKEND'])},{esc(row['YEAR_MONTH'])});"
    )
lines.append("COMMIT;")
lines.append(f"PROMPT DIM_DATE loaded: {len(dates_df)} rows")
lines.append("")

# ─── DIM_CUSTOMER ─────────────────────────────────────────────────────────────
lines.append(f"-- ─── DIM_CUSTOMER ({len(customers_df)} rows) ───────────────────────────────────────────")
for _, row in customers_df.iterrows():
    lines.append(
        f"INSERT INTO DIM_CUSTOMER (CUSTOMER_KEY,CUSTOMER_ID,CUSTOMER_NAME,SEGMENT) VALUES ("
        f"{int(row['CUSTOMER_KEY'])},{esc(row['Customer ID'])},{esc(row['Customer Name'])},"
        f"{esc(row['Segment'])});"
    )
lines.append("COMMIT;")
lines.append(f"PROMPT DIM_CUSTOMER loaded: {len(customers_df)} rows")
lines.append("")

# ─── DIM_PRODUCT ──────────────────────────────────────────────────────────────
lines.append(f"-- ─── DIM_PRODUCT ({len(products_df)} rows) ────────────────────────────────────────────")
for _, row in products_df.iterrows():
    lines.append(
        f"INSERT INTO DIM_PRODUCT (PRODUCT_KEY,PRODUCT_ID,PRODUCT_NAME,CATEGORY,SUB_CATEGORY) VALUES ("
        f"{int(row['PRODUCT_KEY'])},{esc(row['Product ID'])},{esc(row['Product Name'])},"
        f"{esc(row['Category'])},{esc(row['Sub-Category'])});"
    )
lines.append("COMMIT;")
lines.append(f"PROMPT DIM_PRODUCT loaded: {len(products_df)} rows")
lines.append("")

# ─── DIM_LOCATION ─────────────────────────────────────────────────────────────
lines.append(f"-- ─── DIM_LOCATION ({len(locations_df)} rows) ───────────────────────────────────────────")
for _, row in locations_df.iterrows():
    pc = "NULL" if pd.isna(row["Postal Code"]) else str(int(row["Postal Code"]))
    lines.append(
        f"INSERT INTO DIM_LOCATION (LOCATION_KEY,REGION,COUNTRY,STATE,CITY,POSTAL_CODE) VALUES ("
        f"{int(row['LOCATION_KEY'])},{esc(row['Region'])},{esc(row['Country'])},"
        f"{esc(row['State'])},{esc(row['City'])},{pc});"
    )
lines.append("COMMIT;")
lines.append(f"PROMPT DIM_LOCATION loaded: {len(locations_df)} rows")
lines.append("")

# ─── FACT_SALES ───────────────────────────────────────────────────────────────
lines.append(f"-- ─── FACT_SALES ({len(df)} rows) ──────────────────────────────────────────────")
lines.append("-- Note: Profit CAN be negative. This is correct — not an error.")
for idx, row in df.iterrows():
    fact_key     = idx + 1
    date_key     = date_to_key(pd.to_datetime(row["Order Date"]))
    ship_date_key = date_to_key(pd.to_datetime(row["Ship Date"])) if pd.notna(row["Ship Date"]) else "NULL"
    cust_key     = customer_map[row["Customer ID"]]
    prod_key     = product_map[row["Product ID"]]
    loc_key      = location_map[(row["City"], row["State"])]
    ship_key     = ship_mode_map[row["Ship Mode"]]
    pm_pct       = num(row.get("Profit Margin %", None), 2)

    lines.append(
        f"INSERT INTO FACT_SALES (FACT_KEY,DATE_KEY,SHIP_DATE_KEY,CUSTOMER_KEY,PRODUCT_KEY,"
        f"LOCATION_KEY,SHIP_MODE_KEY,ROW_ID,ORDER_ID,SALES,QUANTITY,DISCOUNT,PROFIT,"
        f"SHIP_LEAD_TIME,IS_RETURNED,PROFIT_MARGIN_PCT) VALUES ("
        f"{fact_key},{date_key},{ship_date_key},{cust_key},{prod_key},{loc_key},{ship_key},"
        f"{int(row['Row ID'])},{esc(row['Order ID'])},{num(row['Sales'])},"
        f"{int(row['Quantity'])},{num(row['Discount'])},{num(row['Profit'])},"
        f"{int(row['Ship Lead Time'])},{int(row['Is Returned'])},{pm_pct});"
    )
    # Commit every 1000 rows to avoid large undo segments in Oracle
    if (idx + 1) % 1000 == 0:
        lines.append(f"COMMIT; -- {idx+1} rows committed")

lines.append("COMMIT; -- Final commit")
lines.append(f"PROMPT FACT_SALES loaded: {len(df)} rows")
lines.append("")
lines.append("-- ─── Final verification ─────────────────────────────────────────────────────")
lines.append("SELECT 'FACT_SALES'    AS TBL, COUNT(*) AS ROWS, ROUND(SUM(SALES),2)  AS TOTAL_SALES, ROUND(SUM(PROFIT),2) AS TOTAL_PROFIT FROM FACT_SALES UNION ALL")
lines.append("SELECT 'DIM_CUSTOMER'  AS TBL, COUNT(*) AS ROWS, NULL, NULL FROM DIM_CUSTOMER  UNION ALL")
lines.append("SELECT 'DIM_PRODUCT'   AS TBL, COUNT(*) AS ROWS, NULL, NULL FROM DIM_PRODUCT   UNION ALL")
lines.append("SELECT 'DIM_LOCATION'  AS TBL, COUNT(*) AS ROWS, NULL, NULL FROM DIM_LOCATION  UNION ALL")
lines.append("SELECT 'DIM_DATE'      AS TBL, COUNT(*) AS ROWS, NULL, NULL FROM DIM_DATE      UNION ALL")
lines.append("SELECT 'DIM_SHIP_MODE' AS TBL, COUNT(*) AS ROWS, NULL, NULL FROM DIM_SHIP_MODE;")
lines.append("")
lines.append("PROMPT ============================================================")
lines.append("PROMPT  02_insert_data.sql COMPLETE")
lines.append("PROMPT  Expected: FACT_SALES rows=9994, Sales=2297200.86, Profit=286397.02")
lines.append("PROMPT ============================================================")

# Write to file
with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
    f.write("\n".join(lines))

size_kb = os.path.getsize(OUTPUT_FILE) / 1024
print(f"\n  ✅ Written: {OUTPUT_FILE}")
print(f"     Size: {size_kb:.1f} KB")
print(f"     Total INSERT statements: {len(df) + len(dates_df) + len(customers_df) + len(products_df) + len(locations_df) + 4:,}")
print(f"\n  Run this file in Oracle SQL Developer after 01_create_tables.sql.")
