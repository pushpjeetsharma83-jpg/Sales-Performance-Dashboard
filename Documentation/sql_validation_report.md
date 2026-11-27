# Phase 5 Report: Oracle SQL Analysis & Validation

> [!IMPORTANT]
> **Execution Note:** Oracle Database is not installed in this local environment, so I have **not** run `01_create_tables.sql` through `05_validation_queries.sql` on a live Oracle server yet. This report summarizes my static syntax and logic check of all 5 SQL files against `Dataset/processed/cleaned_sales.csv`, along with the exact queries and expected outputs to verify in **Oracle SQL Developer**.

---

## 1. Review Summary Across All SQL Files

| File | What Was Checked | Status | Notes |
|:-----|:-----------------|:-------|:------|
| [01_create_tables.sql](file:///C:/Users/sharm/.gemini/antigravity/scratch/Sales-Performance-Dashboard/SQL/01_create_tables.sql) | 6 Star Schema tables, PK/FK/CHECK constraints, 4 sequences, 6 indexes | ✅ Valid Oracle SQL | Uses `VARCHAR2`, `NUMBER`, PL/SQL `DROP` blocks, `DATE_KEY` surrogate keys |
| [02_insert_data.sql](file:///C:/Users/sharm/.gemini/antigravity/scratch/Sales-Performance-Dashboard/SQL/02_insert_data.sql) | 14,690 `INSERT` statements + periodic `COMMIT`s | ✅ Valid Oracle SQL | `SET DEFINE OFF` avoids `&` prompt issues; `TO_DATE` uses `'DD-MON-YYYY'` |
| [03_sales_queries.sql](file:///C:/Users/sharm/.gemini/antigravity/scratch/Sales-Performance-Dashboard/SQL/03_sales_queries.sql) | 25 analytical queries | ✅ Valid (2 minor notes) | See Section 2 for Oracle 11g note on Query 20 & discount range note on Query 18 |
| [04_create_views.sql](file:///C:/Users/sharm/.gemini/antigravity/scratch/Sales-Performance-Dashboard/SQL/04_create_views.sql) | 6 Power BI views (`VW_*`) | ✅ Valid & Sound | Uses inner `GROUP BY` before window functions (`LAG`, `SUM() OVER`); `LEFT JOIN` on `SHIP_DATE_KEY` |
| [05_validation_queries.sql](file:///C:/Users/sharm/.gemini/antigravity/scratch/Sales-Performance-Dashboard/SQL/05_validation_queries.sql) | 6 reconciliation & integrity tests | ✅ Ready to Run | Cross-checks row counts, Sales, Profit, Quantity, orphan FKs, and anomalies |

---

## 2. Syntax & Logic Check Findings (25 Queries + 6 Views)

### A. What Works Well
- **Oracle-only syntax:** No MySQL keywords (`LIMIT`, `AUTO_INCREMENT`, `IFNULL`, `STR_TO_DATE`, or `DROP TABLE IF EXISTS`) are used anywhere.
- **Correct Top-N pattern (`Queries 09, 10, 12, 24`):** `ORDER BY ... DESC` is placed inside a subquery before `WHERE ROWNUM <= N` in the outer query, which avoids the common Oracle `ROWNUM` ordering mistake.
- **Window functions (`Queries 11, 13–17, 19, 25`):** Correctly uses `RANK()`, `DENSE_RANK()`, `ROW_NUMBER()`, `LAG()`, `SUM() OVER (ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW)`, and `AVG() OVER (ROWS BETWEEN 2 PRECEDING AND CURRENT ROW)`.
- **Safe division:** Oracle uses floating-point division for `COUNT(DISTINCT ORDER_ID) / COUNT(DISTINCT CUSTOMER_KEY)`, and `CASE` checks prevent divide-by-zero when `PREV_MONTH_SALES` is `0` or `NULL` in `Queries 13 & 14`.
- **6 Power BI Views (`04_create_views.sql`):**
  1. `VW_SALES_MASTER`: Joins `FACT_SALES` with all 5 dimensions while keeping all 9,994 rows (`LEFT JOIN` on `SHIP_DATE_KEY`).
  2. `VW_MONTHLY_SALES_TREND`: Groups by `YEAR_MONTH` in a subquery first, then calculates `LAG()` MoM% and cumulative `SUM() OVER()`.
  3. `VW_REGIONAL_PERFORMANCE`: Groups by `(REGION, STATE)` with margin, average discount, and returned item count.
  4. `VW_CATEGORY_PERFORMANCE`: Groups by `(CATEGORY, SUB_CATEGORY)` with unique product counts.
  5. `VW_PRODUCT_PERFORMANCE`: Per-SKU (`PRODUCT_ID`) summary with `DENSE_RANK()` for Sales and Profit.
  6. `VW_CUSTOMER_SUMMARY`: Customer-level summary (`TOTAL_ORDERS`, `TOTAL_SALES`, `AVG_ORDER_VALUE`, `FIRST_ORDER_DATE`, `LAST_ORDER_DATE`).

### B. 2 Minor Notes to Keep in Mind
1. **Query 20 (`FETCH FIRST 15 ROWS ONLY`):**
   - `FETCH FIRST ...` works on **Oracle 12c and newer**. If your college lab uses **Oracle 11g XE**, Query 20 will give `ORA-00933: SQL command not properly ended`.
   - **Easy fix for Oracle 11g:** Wrap Query 20 in `SELECT * FROM ( ... ORDER BY TOTAL_PROFIT ASC ) WHERE ROWNUM <= 15;`.
2. **Query 18 (`DISCOUNT BETWEEN 0.01 AND 0.10`, `0.11 AND 0.20`, etc.):**
   - I checked `cleaned_sales.csv`: there are only 12 distinct discount values (`0.0, 0.1, 0.15, 0.2, 0.3, 0.32, 0.4, 0.45, 0.5, 0.6, 0.7, 0.8`), so **no rows fall between ranges**.
   - For future datasets with decimal discounts like `0.105`, using `DISCOUNT > 0.10 AND DISCOUNT <= 0.20` would be safer.

---

## 3. Queries to Run in Oracle SQL Developer & Expected Outputs

Run `SQL/05_validation_queries.sql` with **F5 (Run Script)**, then compare your Oracle results against these benchmarks from Python:

### Check 1: Overall KPI Reconciliation (`Query 01` & `Test 2`)
```sql
SELECT
    COUNT(*)                                        AS TOTAL_ROWS,
    COUNT(DISTINCT ORDER_ID)                        AS UNIQUE_ORDERS,
    ROUND(SUM(SALES), 2)                            AS TOTAL_SALES,
    ROUND(SUM(PROFIT), 2)                           AS TOTAL_PROFIT,
    SUM(QUANTITY)                                   AS TOTAL_QUANTITY,
    ROUND(SUM(SALES) / COUNT(DISTINCT ORDER_ID), 2) AS AVG_ORDER_VALUE
FROM FACT_SALES;
```
**Expected Output:**
- `TOTAL_ROWS` = **9,994**
- `UNIQUE_ORDERS` = **5,009**
- `TOTAL_SALES` = **2,297,200.86**
- `TOTAL_PROFIT` = **286,397.02**
- `TOTAL_QUANTITY` = **37,873**
- `AVG_ORDER_VALUE` = **458.61**

### Check 2: Regional & Category Benchmarks (`Test 5`)
- **Regions:** West (`$725,457.82`), East (`$678,781.24`), Central (`$501,239.89`), South (`$391,721.91`)
- **Categories:** Technology (`$836,154.03`), Furniture (`$741,999.80`), Office Supplies (`$719,047.03`)
- **Top 3 Products:**
  1. Canon imageCLASS 2200 Advanced Copier (`$61,599.82`)
  2. Fellowes PB500 Electric Punch Plastic Comb Binding Machine with Manual Bind (`$27,453.38`)
  3. Cisco TelePresence System EX90 Videoconferencing Unit (`$22,638.48`)
- **Top 3 Customers:** Sean Miller (`$25,043.05`), Tamara Chand (`$19,052.22`), Raymond Buch (`$15,117.34`)
- **Top 3 States:** California (`$457,687.63`), New York (`$310,876.27`), Texas (`$170,188.05`)

### Check 3: Understanding `TEST 1` – `TEST 6` in `05_validation_queries.sql`
- **`TEST 1` (Row Counts):** Every table should show `STATUS = 'PASS'` (`FACT_SALES = 9994`, `DIM_CUSTOMER = 793`, `DIM_PRODUCT = 1862`, `DIM_LOCATION = 604`, `DIM_SHIP_MODE = 4`, `DIM_DATE = 1433`).
- **`TEST 2` (Financials):** `RECONCILIATION_STATUS` should return `'PASS - MATCHES PYTHON'`.
- **`TEST 3` (Referential Integrity):** All 5 `ORPHAN_COUNT` rows must equal **`0`**. Anything above `0` means a Foreign Key match failed.
- **`TEST 4` (Data Quality):** Confirms `0` negative sales, `0` zero quantities, `1,871` preserved negative-profit rows, `800` returned line items, and `11` null Vermont postal codes.
- **`TEST 6` (View Check):** `VW_SALES_MASTER` must return `9,994` rows and `VIEW_STATUS = 'PASS'` (showing that the joins did not duplicate or drop any rows).
