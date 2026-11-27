-- =============================================================================
--  FILE    : 05_validation_queries.sql
--  PROJECT : Sales Performance Dashboard
--  PURPOSE : Reconcile Oracle SQL totals against Python Phase 3 benchmarks
--            and verify Star Schema referential integrity.
--
--  PYTHON PHASE 3 BENCHMARKS (Ground Truth from cleaned_sales.csv):
--    - Total Line Items     : 9,994
--    - Unique Orders        : 5,009
--    - Unique Customers     : 793
--    - Unique Products      : 1,862
--    - Unique Locations     : 604
--    - Total Sales          : $2,297,200.86
--    - Total Profit         : $286,397.02
--    - Total Quantity       : 37,873
--    - Negative Profit Rows : 1,871 (legitimate discount losses — preserved)
--    - Null Postal Codes    : 11 (Vermont only)
--    - Returned Line Items  : 800 (296 unique orders)
--
--  HOW TO RUN:
--  1. Run 01_create_tables.sql, 02_insert_data.sql, and 04_create_views.sql.
--  2. Open this file in Oracle SQL Developer and press F5 (Run Script).
-- =============================================================================

PROMPT ============================================================
PROMPT  TEST 1: ROW COUNT RECONCILIATION ACROSS ALL TABLES
PROMPT ============================================================
SELECT 'FACT_SALES'    AS TABLE_NAME, COUNT(*) AS ACTUAL_COUNT, 9994 AS EXPECTED_COUNT,
       CASE WHEN COUNT(*) = 9994 THEN 'PASS' ELSE 'FAIL' END AS STATUS FROM FACT_SALES UNION ALL
SELECT 'DIM_CUSTOMER', COUNT(*),  793, CASE WHEN COUNT(*) =  793 THEN 'PASS' ELSE 'FAIL' END FROM DIM_CUSTOMER UNION ALL
SELECT 'DIM_PRODUCT',  COUNT(*), 1862, CASE WHEN COUNT(*) = 1862 THEN 'PASS' ELSE 'FAIL' END FROM DIM_PRODUCT  UNION ALL
SELECT 'DIM_LOCATION', COUNT(*),  604, CASE WHEN COUNT(*) =  604 THEN 'PASS' ELSE 'FAIL' END FROM DIM_LOCATION UNION ALL
SELECT 'DIM_SHIP_MODE',COUNT(*),    4, CASE WHEN COUNT(*) =    4 THEN 'PASS' ELSE 'FAIL' END FROM DIM_SHIP_MODE UNION ALL
SELECT 'DIM_DATE',     COUNT(*), 1433, CASE WHEN COUNT(*) = 1433 THEN 'PASS' ELSE 'FAIL' END FROM DIM_DATE;

PROMPT ============================================================
PROMPT  TEST 2: FINANCIAL & OPERATIONAL KPI RECONCILIATION
PROMPT ============================================================
SELECT
    COUNT(*)                                        AS TOTAL_ROWS,
    COUNT(DISTINCT ORDER_ID)                        AS UNIQUE_ORDERS,
    ROUND(SUM(SALES), 2)                            AS TOTAL_SALES,
    ROUND(SUM(PROFIT), 2)                           AS TOTAL_PROFIT,
    SUM(QUANTITY)                                   AS TOTAL_QUANTITY,
    ROUND(SUM(SALES) / COUNT(DISTINCT ORDER_ID), 2) AS AVG_ORDER_VALUE,
    CASE
        WHEN ABS(SUM(SALES)  - 2297200.86) < 0.05
         AND ABS(SUM(PROFIT) -  286397.02) < 0.05
         AND SUM(QUANTITY)   = 37873
         AND COUNT(DISTINCT ORDER_ID) = 5009
        THEN 'PASS - MATCHES PYTHON'
        ELSE 'FAIL - VARIANCE DETECTED'
    END AS RECONCILIATION_STATUS
FROM FACT_SALES;

PROMPT ============================================================
PROMPT  TEST 3: REFERENTIAL INTEGRITY (ORPHAN FOREIGN KEY CHECK)
PROMPT ============================================================
-- Every count below MUST be 0 (zero orphan records).
SELECT 'Orphan DATE_KEY'      AS CHECK_NAME, COUNT(*) AS ORPHAN_COUNT FROM FACT_SALES f LEFT JOIN DIM_DATE d      ON f.DATE_KEY = d.DATE_KEY           WHERE d.DATE_KEY IS NULL      UNION ALL
SELECT 'Orphan CUSTOMER_KEY',                COUNT(*)                 FROM FACT_SALES f LEFT JOIN DIM_CUSTOMER c  ON f.CUSTOMER_KEY = c.CUSTOMER_KEY   WHERE c.CUSTOMER_KEY IS NULL  UNION ALL
SELECT 'Orphan PRODUCT_KEY',                 COUNT(*)                 FROM FACT_SALES f LEFT JOIN DIM_PRODUCT p   ON f.PRODUCT_KEY = p.PRODUCT_KEY     WHERE p.PRODUCT_KEY IS NULL   UNION ALL
SELECT 'Orphan LOCATION_KEY',                COUNT(*)                 FROM FACT_SALES f LEFT JOIN DIM_LOCATION l  ON f.LOCATION_KEY = l.LOCATION_KEY   WHERE l.LOCATION_KEY IS NULL  UNION ALL
SELECT 'Orphan SHIP_MODE_KEY',               COUNT(*)                 FROM FACT_SALES f LEFT JOIN DIM_SHIP_MODE s ON f.SHIP_MODE_KEY = s.SHIP_MODE_KEY WHERE s.SHIP_MODE_KEY IS NULL;

PROMPT ============================================================
PROMPT  TEST 4: DATA QUALITY CHECKS (ANOMALIES & PRESERVED LOSSES)
PROMPT ============================================================
SELECT 'Negative Sales (Expected 0)'         AS DQ_CHECK, COUNT(*) AS ACTUAL_COUNT, CASE WHEN COUNT(*) = 0    THEN 'PASS' ELSE 'FAIL' END AS STATUS FROM FACT_SALES WHERE SALES <= 0 UNION ALL
SELECT 'Zero/Neg Quantity (Expected 0)',                  COUNT(*),                 CASE WHEN COUNT(*) = 0    THEN 'PASS' ELSE 'FAIL' END           FROM FACT_SALES WHERE QUANTITY <= 0 UNION ALL
SELECT 'Negative Profit (Expected 1871)',                 COUNT(*),                 CASE WHEN COUNT(*) = 1871 THEN 'PASS' ELSE 'FAIL' END           FROM FACT_SALES WHERE PROFIT < 0 UNION ALL
SELECT 'Returned Line Items (Expected 800)',              COUNT(*),                 CASE WHEN COUNT(*) = 800  THEN 'PASS' ELSE 'FAIL' END           FROM FACT_SALES WHERE IS_RETURNED = 1 UNION ALL
SELECT 'Null Postal Code Rows (Expected 11)',             COUNT(*),                 CASE WHEN COUNT(*) = 11   THEN 'PASS' ELSE 'FAIL' END           FROM FACT_SALES f JOIN DIM_LOCATION l ON f.LOCATION_KEY = l.LOCATION_KEY WHERE l.POSTAL_CODE IS NULL;

PROMPT ============================================================
PROMPT  TEST 5: REGIONAL & CATEGORY BREAKDOWN RECONCILIATION
PROMPT ============================================================
-- Compare Region totals against Python EDA:
--   West=$725,457.82 | East=$678,781.24 | Central=$501,239.89 | South=$391,721.91
SELECT
    l.REGION,
    ROUND(SUM(f.SALES), 2)  AS ORACLE_SALES,
    ROUND(SUM(f.PROFIT), 2) AS ORACLE_PROFIT
FROM FACT_SALES   f
JOIN DIM_LOCATION l ON f.LOCATION_KEY = l.LOCATION_KEY
GROUP BY l.REGION
ORDER BY ORACLE_SALES DESC;

-- Compare Category totals against Python EDA:
--   Technology=$836,154.03 | Furniture=$741,999.80 | Office Supplies=$719,047.03
SELECT
    p.CATEGORY,
    ROUND(SUM(f.SALES), 2)  AS ORACLE_SALES,
    ROUND(SUM(f.PROFIT), 2) AS ORACLE_PROFIT
FROM FACT_SALES  f
JOIN DIM_PRODUCT p ON f.PRODUCT_KEY = p.PRODUCT_KEY
GROUP BY p.CATEGORY
ORDER BY ORACLE_SALES DESC;

PROMPT ============================================================
PROMPT  TEST 6: VIEW RECONCILIATION (VW_SALES_MASTER vs FACT_SALES)
PROMPT ============================================================
SELECT
    COUNT(*)                AS VIEW_ROWS,
    ROUND(SUM(SALES), 2)    AS VIEW_TOTAL_SALES,
    ROUND(SUM(PROFIT), 2)   AS VIEW_TOTAL_PROFIT,
    CASE
        WHEN COUNT(*) = 9994 AND ABS(SUM(SALES) - 2297200.86) < 0.05
        THEN 'PASS' ELSE 'FAIL'
    END AS VIEW_STATUS
FROM VW_SALES_MASTER;
