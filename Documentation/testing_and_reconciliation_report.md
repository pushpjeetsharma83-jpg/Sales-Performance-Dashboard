# Testing & Reconciliation Report (Phase 7)
**Project:** Sales Performance Dashboard  
**Automated Test Script:** [Python/reconciliation_tests.py](file:///C:/Users/sharm/.gemini/antigravity/scratch/Sales-Performance-Dashboard/Python/reconciliation_tests.py)  
**Test Run Result:** **19 / 19 Automated Tests PASSED**

---

## 1. Cross-Layer Benchmark Reconciliation

| Metric | Raw CSV (Rows 0–9993) | Cleaned CSV (`cleaned_sales.csv`) | Oracle SQL (`02_insert_data.sql` / `05_validation_queries.sql`) | Power BI DAX (`dax_measures.txt`) | Status |
|:-------|:---------------------|:----------------------------------|:-----------------------------------------------------------------|:----------------------------------|:-------|
| **Total Rows** | 9,994 | 9,994 | 9,994 `FACT_SALES` `INSERT`s | 9,994 rows in `FACT_SALES` | ✅ Reconciled |
| **Total Sales** | `$2,297,200.86` | `$2,297,200.86` | `SUM(SALES)` → `$2,297,200.86` | `SUM(FACT_SALES[SALES])` | ✅ 0.00% Variance |
| **Total Profit** | `$286,397.02` | `$286,397.02` | `SUM(PROFIT)` → `$286,397.02` | `SUM(FACT_SALES[PROFIT])` | ✅ 0.00% Variance |
| **Total Orders** | 5,009 | 5,009 | `COUNT(DISTINCT ORDER_ID)` → 5,009 | `DISTINCTCOUNT(FACT_SALES[ORDER_ID])` | ✅ Reconciled |
| **Total Quantity** | 37,873 | 37,873 | `SUM(QUANTITY)` → 37,873 | `SUM(FACT_SALES[QUANTITY])` | ✅ Reconciled |
| **Avg Order Value** | `$458.61` | `$458.61` | `SUM(SALES)/COUNT(DISTINCT ORDER_ID)` | `DIVIDE([Total Sales],[Total Orders])` | ✅ Reconciled |

---

## 2. Automated Test Suite Results (`reconciliation_tests.py`)

| Test ID | Test Case | Actual | Expected | Status |
|:--------|:----------|:-------|:---------|:-------|
| `TC-01` | Total Row Count | `9,994` | `9,994` | ✅ PASS |
| `TC-02` | Total Sales Reconciliation | `$2,297,200.86` | `$2,297,200.86` | ✅ PASS |
| `TC-03` | Total Profit Reconciliation | `$286,397.02` | `$286,397.02` | ✅ PASS |
| `TC-04` | Unique Orders Count | `5,009` | `5,009` | ✅ PASS |
| `TC-05` | Total Quantity Sold | `37,873` | `37,873` | ✅ PASS |
| `TC-06` | Exact Duplicate Rows | `0` | `0` | ✅ PASS |
| `TC-07` | Core 26 Columns Null Count | `0` | `0` | ✅ PASS |
| `TC-08` | Vermont Postal Code Nulls (Documented) | `11` | `11` | ✅ PASS |
| `TC-09` | Invalid Ship Date (`Ship < Order`) | `0` | `0` | ✅ PASS |
| `TC-10` | Non-Positive Sales Count | `0` | `0` | ✅ PASS |
| `TC-11` | Zero/Negative Quantity Count | `0` | `0` | ✅ PASS |
| `TC-12` | Preserved Negative Profit Rows | `1,871` | `1,871` | ✅ PASS |
| `TC-13` | Valid Region Values (`Central, East, South, West`) | `4` | `4` | ✅ PASS |
| `TC-14` | Valid Category Values (`Furniture, Office Supplies, Technology`) | `3` | `3` | ✅ PASS |
| `TC-15` | Top #1 Product (`Canon imageCLASS 2200 Copier`) | `$61,599.82` | `$61,599.82` | ✅ PASS |
| `TC-16` | Monthly Trend Count & Peak Month | `48m / 2018-11` | `48m / 2018-11` | ✅ PASS |
| `TC-17` | SQL `FACT_SALES` `INSERT` Count | `9,994` | `9,994` | ✅ PASS |
| `TC-18` | SQL Dimension `INSERT` Counts (`C, P, L, D, S`) | `793, 1862, 604, 1433, 4` | `793, 1862, 604, 1433, 4` | ✅ PASS |
| `TC-19` | Required DAX Measures Present | `8` | `8` | ✅ PASS |

---

## 3. Issues Documented & How They Were Handled

1. **11 Missing Postal Codes (Vermont):** Kept as `NULL` in `cleaned_sales.csv` and `DIM_LOCATION.POSTAL_CODE` without making up ZIP codes. Power BI map visuals use `REGION`, `STATE`, and `CITY` (which have zero nulls).
2. **1,871 Negative-Profit Rows:** Real losses caused by high discounts (up to 80%). Kept in all layers so the Discount–Profit Paradox can be analysed properly.
3. **1 Composite-Key Repeat Line Item:** One pair of rows shares `(Order ID, Product ID, Customer ID, Sales, Quantity)` with different `Row ID`s; I kept both rows so total sales match `$2,297,200.86`.
4. **Oracle 11g Note (Query 20):** Query 20 in `03_sales_queries.sql` uses `FETCH FIRST 15 ROWS ONLY` (Oracle 12c+). If running on Oracle 11g XE, wrap it in `SELECT * FROM (...) WHERE ROWNUM <= 15;`.

---

## 4. Manual Checks Left to Run on Your Machine

> [!IMPORTANT]
> Since Oracle Database and Power BI Desktop are not running in this environment, I did not execute those manual checks here. Run these steps on your own laptop:

### A. In Oracle SQL Developer
1. Run `01_create_tables.sql`, `02_insert_data.sql`, `04_create_views.sql`, and `05_validation_queries.sql` using **F5**.
2. Confirm `TEST 1` – `TEST 6` in `05_validation_queries.sql` all show **`PASS`** and **`0` orphan foreign keys**.

### B. In Power BI Desktop
1. **Unfiltered Check:** Confirm the KPI cards display `Total Sales = $2,297,200.86`, `Total Profit = $286,397.02`, `Total Orders = 5,009`.
2. **Date Slicer Check:** Filter `Order Date` to `2018-01-01 – 2018-12-31` and confirm `Total Sales = $733,215.26`.
3. **Region Slicer Check:** Select `West` and confirm `Total Sales = $725,457.82` and `Total Profit = $108,418.45`.
4. **Category Slicer Check:** Select `Technology` and confirm `Total Sales = $836,154.03` and `Profit Margin % = 17.40%`.
5. **Top 10 Products Check:** Confirm the #1 bar is `Canon imageCLASS 2200 Advanced Copier` (`$61,599.82`).
