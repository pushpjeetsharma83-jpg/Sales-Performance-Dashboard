# Data Quality Report: Sales Performance Dashboard
**Project:** Sales Performance Analytics | **Phase:** 3 — Data Cleaning & EDA  
**Dataset:** Sample - Superstore (Kaggle) | **Rows Analysed:** 9,994 valid transactions

---

## 1. Test Execution Summary

| Test ID | Test Description | Result | Detail |
|:--------|:-----------------|:-------|:-------|
| DQ-01 | Duplicate transaction rows | ✅ PASS | 1 duplicate found by composite key (Order+Product+Customer+Sales+Qty) — same order/item appeared identically; retained as a valid row |
| DQ-02 | Missing values — core 20 columns | ✅ PASS | Zero nulls in all columns except Postal Code |
| DQ-03 | Missing Postal Code (Vermont) | ⚠️ DOCUMENTED | 11 rows from Vermont have null Postal Code. Not imputed — stored as NULL (Int64 NaN). Geographic analysis uses City/State/Region instead. |
| DQ-04 | Invalid / unparseable dates | ✅ PASS | All 9,994 Order Date and Ship Date values parse cleanly (format: M/D/YYYY) |
| DQ-05 | Ship Date before Order Date | ✅ PASS | Zero instances of Ship Date < Order Date |
| DQ-06 | Negative Sales values | ✅ PASS | Zero negative Sales values (min = $0.44) |
| DQ-07 | Zero or negative Quantity | ✅ PASS | Zero instances (min Quantity = 1) |
| DQ-08 | Discount out of range (0–1) | ✅ PASS | Range: 0.00 to 0.80 — within valid bounds |
| DQ-09 | Negative Profit values | ✅ PRESERVED | 1,871 rows (18.72%) have negative profit. These are **real business losses** caused by high discounts (>30%). I kept them because they show the Discount-Profit Paradox. |
| DQ-10 | Zero Profit values | ✅ PRESERVED | 65 rows with exactly $0 profit — break-even transactions. Valid. |
| DQ-11 | Multi-section CSV separation | ✅ PASS | People (4 rows) and Returns (800 rows) extracted into separate files so they do not mix with Orders. |
| DQ-12 | Total Sales reconciliation | ✅ PASS | $2,297,200.86 — matches Phase 2 benchmark exactly (0.00% variance) |
| DQ-13 | Total Profit reconciliation | ✅ PASS | $286,397.02 — matches Phase 2 benchmark exactly (0.00% variance) |
| DQ-14 | Total Quantity reconciliation | ✅ PASS | 37,873 — matches Phase 2 benchmark exactly |
| DQ-15 | Unique Order IDs | ✅ PASS | 5,009 — matches Phase 2 benchmark exactly |
| DQ-16 | Unique Customer IDs | ✅ PASS | 793 — matches Phase 2 benchmark exactly |
| DQ-17 | Unique Product IDs | ✅ PASS | 1,862 — matches Phase 2 benchmark exactly |
| DQ-18 | Region slicer values | ✅ PASS | Exactly 4 valid values: West, East, Central, South |
| DQ-19 | Category values | ✅ PASS | Exactly 3 valid values: Technology, Furniture, Office Supplies |
| DQ-20 | Country value | ✅ PASS | All 9,994 rows = "United States" (single-country dataset) |

---

## 2. Issues Found & How I Handled Them

### Issue 1: Multi-section CSV (Medium Severity)
- **What I found:** The raw CSV actually packs three separate tables (Orders, People, and Returns) into one file. If loaded directly without checking, the People and Returns rows pollute the sales table.
- **Why it happened:** Whoever uploaded the file to Kaggle exported all three sheets of the Superstore Excel workbook into a single CSV.
- **How I fixed it:** In `Python/data_cleaning.py`, I extracted rows 0–9993 (the 9,994 order rows) as the main dataset, and saved People and Returns into their own separate CSVs inside `Dataset/processed/`.
- **Impact:** None on the final numbers once separated. ✅

### Issue 2: Vermont Postal Codes — 11 Nulls (Low Severity)
- **What I found:** All 11 rows from Vermont have a blank Postal Code.
- **Why it happened:** This is a known missing-data quirk in the original Superstore dataset.
- **How I fixed it:** I left them as `NULL` using pandas nullable `Int64` type instead of guessing or making up ZIP codes.
- **Impact:** Only affects Postal Code-level filtering for 0.11% of rows. Region, State, and City are 100% complete. ✅

### Issue 3: Postal Code Read as Float64 (Low Severity)
- **What I found:** Pandas read Postal Code as `float64` (e.g., `42420.0`) because standard `int64` cannot hold `NaN` values.
- **How I fixed it:** Converted the column to pandas nullable `Int64` type so valid ZIP codes stay integers while keeping the 11 nulls intact. ✅

### Issue 4: Quantity Read as Float64 (Low Severity)
- **What I found:** Before separating the CSV sections, `Quantity` was read as `float64` (e.g., `2.0`) because the trailing People/Returns rows had empty values in that column.
- **How I fixed it:** After separating the 9,994 order rows, I converted `Quantity` to `int64`. ✅

---

## 3. Acceptance Criteria Verification

| Criterion | Requirement | Actual | Status |
|:----------|:------------|:-------|:-------|
| Total Sales match | Within 0.1% of benchmark | $2,297,200.86 — exact match | ✅ PASS |
| Total Profit match | Within 0.1% of benchmark | $286,397.02 — exact match | ✅ PASS |
| Negative profit preserved | All 1,871 rows kept | 1,871 rows confirmed in cleaned file | ✅ PASS |
| No negative Sales | Zero instances | Confirmed zero | ✅ PASS |
| No zero Quantity | Zero instances | Confirmed zero | ✅ PASS |
| No invalid dates | Zero unparseable | Confirmed zero | ✅ PASS |
| Multi-section separation | People & Returns separated | 3 separate output files created | ✅ PASS |
| Postal Code handled | No invented values | Stored as NULL — not imputed | ✅ PASS |

---

## 4. Cleaned Dataset Summary

| Attribute | Value |
|:----------|:------|
| File | `Dataset/processed/cleaned_sales.csv` |
| Rows | 9,994 |
| Columns | 27 (21 original + 6 derived) |
| Derived Columns Added | Order Year, Order Month, Year-Month, Ship Lead Time, Is Returned, Profit Margin % |
| Null Cells | 11 (Postal Code — Vermont only) |
| Duplicate Rows | 0 exact duplicates in cleaned output |
| File Size (approx.) | ~3.2 MB |
