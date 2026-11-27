-- =============================================================================
--  FILE    : 04_create_views.sql
--  PROJECT : Sales Performance Dashboard
--  PURPOSE : Create reusable Oracle SQL Views for Power BI and reporting.
--
--  WHY VIEWS? (Beginner explanation)
--  ----------------------------------
--  A VIEW is a saved SQL query that behaves like a virtual table.
--  Instead of writing complex 5-table JOINs every time in Power BI or
--  reporting tools, we pre-build clean views here. Power BI can either:
--    - Import the Star Schema tables directly (recommended for DAX), OR
--    - Connect directly to these pre-aggregated views for fast prototyping.
--
--  HOW TO RUN:
--  1. Run 01_create_tables.sql and 02_insert_data.sql first.
--  2. Open this file in Oracle SQL Developer and press F5 (Run Script).
-- =============================================================================

-- ─────────────────────────────────────────────────────────────────────────────
-- VIEW 1: VW_SALES_MASTER
-- PURPOSE : Flattened master view joining FACT_SALES with all 5 dimensions.
--           Ideal for quick ad-hoc queries or flat Power BI import.
-- ─────────────────────────────────────────────────────────────────────────────
CREATE OR REPLACE VIEW VW_SALES_MASTER AS
SELECT
    f.FACT_KEY,
    f.ROW_ID,
    f.ORDER_ID,
    -- Date Attributes
    d.FULL_DATE         AS ORDER_DATE,
    d.YEAR              AS ORDER_YEAR,
    d.QUARTER           AS ORDER_QUARTER,
    d.MONTH_NUM         AS ORDER_MONTH_NUM,
    d.MONTH_NAME        AS ORDER_MONTH_NAME,
    d.YEAR_MONTH,
    sd.FULL_DATE        AS SHIP_DATE,
    f.SHIP_LEAD_TIME,
    -- Customer Attributes
    c.CUSTOMER_ID,
    c.CUSTOMER_NAME,
    c.SEGMENT,
    -- Location Attributes
    l.REGION,
    l.COUNTRY,
    l.STATE,
    l.CITY,
    l.POSTAL_CODE,
    -- Product Attributes
    p.PRODUCT_ID,
    p.PRODUCT_NAME,
    p.CATEGORY,
    p.SUB_CATEGORY,
    -- Shipping Attribute
    s.SHIP_MODE_NAME    AS SHIP_MODE,
    -- Financial & Operational Measures
    f.SALES,
    f.QUANTITY,
    f.DISCOUNT,
    f.PROFIT,
    f.PROFIT_MARGIN_PCT,
    f.IS_RETURNED
FROM FACT_SALES     f
JOIN DIM_DATE       d  ON f.DATE_KEY      = d.DATE_KEY
LEFT JOIN DIM_DATE  sd ON f.SHIP_DATE_KEY = sd.DATE_KEY
JOIN DIM_CUSTOMER   c  ON f.CUSTOMER_KEY  = c.CUSTOMER_KEY
JOIN DIM_PRODUCT    p  ON f.PRODUCT_KEY   = p.PRODUCT_KEY
JOIN DIM_LOCATION   l  ON f.LOCATION_KEY  = l.LOCATION_KEY
JOIN DIM_SHIP_MODE  s  ON f.SHIP_MODE_KEY = s.SHIP_MODE_KEY;

COMMENT ON TABLE VW_SALES_MASTER IS 'Denormalized master view joining FACT_SALES with all dimensions.';

-- ─────────────────────────────────────────────────────────────────────────────
-- VIEW 2: VW_MONTHLY_SALES_TREND
-- PURPOSE : Pre-aggregated monthly time-series view with MoM growth & running total.
-- ─────────────────────────────────────────────────────────────────────────────
CREATE OR REPLACE VIEW VW_MONTHLY_SALES_TREND AS
SELECT
    YEAR_MONTH,
    ORDER_YEAR,
    ORDER_MONTH_NUM,
    ORDER_MONTH_NAME,
    TOTAL_ORDERS,
    TOTAL_QUANTITY,
    MONTHLY_SALES,
    MONTHLY_PROFIT,
    PROFIT_MARGIN_PCT,
    LAG(MONTHLY_SALES) OVER (ORDER BY YEAR_MONTH) AS PREV_MONTH_SALES,
    CASE
        WHEN LAG(MONTHLY_SALES) OVER (ORDER BY YEAR_MONTH) IS NULL THEN NULL
        WHEN LAG(MONTHLY_SALES) OVER (ORDER BY YEAR_MONTH) = 0     THEN NULL
        ELSE ROUND(
            ((MONTHLY_SALES - LAG(MONTHLY_SALES) OVER (ORDER BY YEAR_MONTH))
             / LAG(MONTHLY_SALES) OVER (ORDER BY YEAR_MONTH)) * 100, 2
        )
    END AS MOM_GROWTH_PCT,
    ROUND(
        SUM(MONTHLY_SALES) OVER (ORDER BY YEAR_MONTH ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW),
        2
    ) AS CUMULATIVE_SALES
FROM (
    SELECT
        d.YEAR_MONTH,
        d.YEAR                                      AS ORDER_YEAR,
        d.MONTH_NUM                                 AS ORDER_MONTH_NUM,
        d.MONTH_NAME                                AS ORDER_MONTH_NAME,
        COUNT(DISTINCT f.ORDER_ID)                  AS TOTAL_ORDERS,
        SUM(f.QUANTITY)                             AS TOTAL_QUANTITY,
        ROUND(SUM(f.SALES), 2)                      AS MONTHLY_SALES,
        ROUND(SUM(f.PROFIT), 2)                     AS MONTHLY_PROFIT,
        ROUND((SUM(f.PROFIT)/SUM(f.SALES))*100, 2)  AS PROFIT_MARGIN_PCT
    FROM FACT_SALES f
    JOIN DIM_DATE   d ON f.DATE_KEY = d.DATE_KEY
    GROUP BY d.YEAR_MONTH, d.YEAR, d.MONTH_NUM, d.MONTH_NAME
);

-- ─────────────────────────────────────────────────────────────────────────────
-- VIEW 3: VW_REGIONAL_PERFORMANCE
-- PURPOSE : Regional & State-level sales, profit, margin, and return metrics.
-- ─────────────────────────────────────────────────────────────────────────────
CREATE OR REPLACE VIEW VW_REGIONAL_PERFORMANCE AS
SELECT
    l.REGION,
    l.STATE,
    COUNT(DISTINCT f.ORDER_ID)                      AS TOTAL_ORDERS,
    COUNT(DISTINCT f.CUSTOMER_KEY)                  AS UNIQUE_CUSTOMERS,
    SUM(f.QUANTITY)                                 AS TOTAL_QUANTITY,
    ROUND(SUM(f.SALES), 2)                          AS TOTAL_SALES,
    ROUND(SUM(f.PROFIT), 2)                         AS TOTAL_PROFIT,
    ROUND((SUM(f.PROFIT)/SUM(f.SALES))*100, 2)      AS PROFIT_MARGIN_PCT,
    ROUND(AVG(f.DISCOUNT)*100, 2)                   AS AVG_DISCOUNT_PCT,
    SUM(f.IS_RETURNED)                              AS RETURNED_LINE_ITEMS
FROM FACT_SALES   f
JOIN DIM_LOCATION l ON f.LOCATION_KEY = l.LOCATION_KEY
GROUP BY l.REGION, l.STATE;

-- ─────────────────────────────────────────────────────────────────────────────
-- VIEW 4: VW_CATEGORY_PERFORMANCE
-- PURPOSE : Category and Sub-Category performance summary.
-- ─────────────────────────────────────────────────────────────────────────────
CREATE OR REPLACE VIEW VW_CATEGORY_PERFORMANCE AS
SELECT
    p.CATEGORY,
    p.SUB_CATEGORY,
    COUNT(DISTINCT p.PRODUCT_KEY)                   AS UNIQUE_PRODUCTS,
    COUNT(DISTINCT f.ORDER_ID)                      AS TOTAL_ORDERS,
    SUM(f.QUANTITY)                                 AS TOTAL_QUANTITY,
    ROUND(SUM(f.SALES), 2)                          AS TOTAL_SALES,
    ROUND(SUM(f.PROFIT), 2)                         AS TOTAL_PROFIT,
    ROUND((SUM(f.PROFIT)/SUM(f.SALES))*100, 2)      AS PROFIT_MARGIN_PCT,
    ROUND(AVG(f.DISCOUNT)*100, 2)                   AS AVG_DISCOUNT_PCT
FROM FACT_SALES  f
JOIN DIM_PRODUCT p ON f.PRODUCT_KEY = p.PRODUCT_KEY
GROUP BY p.CATEGORY, p.SUB_CATEGORY;

-- ─────────────────────────────────────────────────────────────────────────────
-- VIEW 5: VW_PRODUCT_PERFORMANCE
-- PURPOSE : Product-level sales, profit, and ranking for Top-N visuals.
-- ─────────────────────────────────────────────────────────────────────────────
CREATE OR REPLACE VIEW VW_PRODUCT_PERFORMANCE AS
SELECT
    p.PRODUCT_ID,
    p.PRODUCT_NAME,
    p.CATEGORY,
    p.SUB_CATEGORY,
    COUNT(DISTINCT f.ORDER_ID)                      AS TOTAL_ORDERS,
    SUM(f.QUANTITY)                                 AS TOTAL_QUANTITY,
    ROUND(SUM(f.SALES), 2)                          AS TOTAL_SALES,
    ROUND(SUM(f.PROFIT), 2)                         AS TOTAL_PROFIT,
    ROUND((SUM(f.PROFIT)/SUM(f.SALES))*100, 2)      AS PROFIT_MARGIN_PCT,
    DENSE_RANK() OVER (ORDER BY SUM(f.SALES) DESC)  AS SALES_RANK,
    DENSE_RANK() OVER (ORDER BY SUM(f.PROFIT) DESC) AS PROFIT_RANK
FROM FACT_SALES  f
JOIN DIM_PRODUCT p ON f.PRODUCT_KEY = p.PRODUCT_KEY
GROUP BY p.PRODUCT_ID, p.PRODUCT_NAME, p.CATEGORY, p.SUB_CATEGORY;

-- ─────────────────────────────────────────────────────────────────────────────
-- VIEW 6: VW_CUSTOMER_SUMMARY
-- PURPOSE : Customer lifetime value (CLV), order frequency, and segment view.
-- ─────────────────────────────────────────────────────────────────────────────
CREATE OR REPLACE VIEW VW_CUSTOMER_SUMMARY AS
SELECT
    c.CUSTOMER_ID,
    c.CUSTOMER_NAME,
    c.SEGMENT,
    COUNT(DISTINCT f.ORDER_ID)                      AS TOTAL_ORDERS,
    SUM(f.QUANTITY)                                 AS TOTAL_QUANTITY,
    ROUND(SUM(f.SALES), 2)                          AS TOTAL_SALES,
    ROUND(SUM(f.PROFIT), 2)                         AS TOTAL_PROFIT,
    ROUND(SUM(f.SALES)/COUNT(DISTINCT f.ORDER_ID), 2) AS AVG_ORDER_VALUE,
    MIN(d.FULL_DATE)                                AS FIRST_ORDER_DATE,
    MAX(d.FULL_DATE)                                AS LAST_ORDER_DATE
FROM FACT_SALES   f
JOIN DIM_CUSTOMER c ON f.CUSTOMER_KEY = c.CUSTOMER_KEY
JOIN DIM_DATE     d ON f.DATE_KEY     = d.DATE_KEY
GROUP BY c.CUSTOMER_ID, c.CUSTOMER_NAME, c.SEGMENT;

-- Verify all 6 views were created without compilation errors
SELECT VIEW_NAME
FROM   USER_VIEWS
WHERE  VIEW_NAME LIKE 'VW_%'
ORDER BY VIEW_NAME;

PROMPT ============================================================
PROMPT  04_create_views.sql COMPLETE — 6 analytical views created
PROMPT ============================================================
