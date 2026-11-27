-- =============================================================================
--  FILE    : 03_sales_queries.sql
--  PROJECT : Sales Performance Dashboard
--  PURPOSE : 25 production-grade Oracle SQL analytical queries covering
--            KPIs, trends, rankings, window functions, and business insights.
--
--  HOW TO RUN:
--  Run each query individually in Oracle SQL Developer:
--    - Highlight the query and press Ctrl+Enter (Run Statement).
--    - OR press F5 to run the entire script and see all results.
--
--  PRE-REQUISITE:
--    01_create_tables.sql and 02_insert_data.sql must have been executed.
--
--  ORACLE-SPECIFIC FEATURES USED:
--    RANK(), DENSE_RANK(), ROW_NUMBER()   -- Analytical / Window functions
--    SUM() OVER(), AVG() OVER()           -- Running totals / moving averages
--    LAG()                                -- Access previous row value
--    DECODE(), CASE WHEN                  -- Conditional logic
--    TO_CHAR(), TRUNC()                   -- Date formatting
--    CONNECT BY (hierarchical)            -- Oracle-specific tree queries
--    ROLLUP                               -- Subtotals
-- =============================================================================

-- ─────────────────────────────────────────────────────────────────────────────
-- QUERY 01: Total Sales KPIs
-- Business Question: What are the overall sales performance metrics?
-- ─────────────────────────────────────────────────────────────────────────────
-- WHAT: Aggregate the five most important business KPIs in one query.
SELECT
    COUNT(*)                                AS TOTAL_LINE_ITEMS,
    COUNT(DISTINCT ORDER_ID)                AS TOTAL_ORDERS,
    ROUND(SUM(SALES), 2)                    AS TOTAL_SALES,
    ROUND(SUM(PROFIT), 2)                   AS TOTAL_PROFIT,
    ROUND(SUM(QUANTITY))                    AS TOTAL_QUANTITY,
    ROUND(SUM(SALES) / COUNT(DISTINCT ORDER_ID), 2)         AS AVG_ORDER_VALUE,
    ROUND((SUM(PROFIT) / SUM(SALES)) * 100, 2)              AS PROFIT_MARGIN_PCT,
    ROUND(AVG(DISCOUNT) * 100, 2)           AS AVG_DISCOUNT_PCT
FROM FACT_SALES;
-- Expected: TOTAL_SALES=2297200.86, TOTAL_PROFIT=286397.02, TOTAL_LINE_ITEMS=9994

-- ─────────────────────────────────────────────────────────────────────────────
-- QUERY 02: Total Orders and Unique Customers
-- Business Question: How many orders have been placed and by how many customers?
-- ─────────────────────────────────────────────────────────────────────────────
SELECT
    COUNT(DISTINCT f.ORDER_ID)      AS TOTAL_ORDERS,
    COUNT(DISTINCT f.CUSTOMER_KEY)  AS TOTAL_CUSTOMERS,
    COUNT(DISTINCT f.PRODUCT_KEY)   AS TOTAL_PRODUCTS,
    COUNT(DISTINCT f.LOCATION_KEY)  AS TOTAL_LOCATIONS,
    ROUND(COUNT(DISTINCT f.ORDER_ID) / COUNT(DISTINCT f.CUSTOMER_KEY), 2) AS AVG_ORDERS_PER_CUSTOMER
FROM FACT_SALES f;

-- ─────────────────────────────────────────────────────────────────────────────
-- QUERY 03: Yearly Sales and Profit
-- Business Question: How did sales and profit grow each year?
-- ─────────────────────────────────────────────────────────────────────────────
SELECT
    d.YEAR,
    COUNT(DISTINCT f.ORDER_ID)          AS ORDERS,
    ROUND(SUM(f.SALES), 2)              AS TOTAL_SALES,
    ROUND(SUM(f.PROFIT), 2)             AS TOTAL_PROFIT,
    ROUND((SUM(f.PROFIT)/SUM(f.SALES))*100, 2)  AS PROFIT_MARGIN_PCT,
    ROUND(SUM(f.QUANTITY))              AS TOTAL_QTY
FROM      FACT_SALES f
JOIN      DIM_DATE   d ON f.DATE_KEY = d.DATE_KEY
GROUP BY  d.YEAR
ORDER BY  d.YEAR;

-- ─────────────────────────────────────────────────────────────────────────────
-- QUERY 04: Monthly Sales Trend (all 48 months)
-- Business Question: What is the month-by-month sales trend?
-- ─────────────────────────────────────────────────────────────────────────────
SELECT
    d.YEAR_MONTH,
    d.YEAR,
    d.MONTH_NUM,
    d.MONTH_NAME,
    COUNT(DISTINCT f.ORDER_ID)      AS ORDERS,
    ROUND(SUM(f.SALES), 2)          AS MONTHLY_SALES,
    ROUND(SUM(f.PROFIT), 2)         AS MONTHLY_PROFIT
FROM      FACT_SALES f
JOIN      DIM_DATE   d ON f.DATE_KEY = d.DATE_KEY
GROUP BY  d.YEAR_MONTH, d.YEAR, d.MONTH_NUM, d.MONTH_NAME
ORDER BY  d.YEAR, d.MONTH_NUM;

-- ─────────────────────────────────────────────────────────────────────────────
-- QUERY 05: Average Order Value (AOV) by Year
-- Business Question: Is the average transaction size growing?
-- ─────────────────────────────────────────────────────────────────────────────
SELECT
    d.YEAR,
    COUNT(DISTINCT f.ORDER_ID)                              AS ORDERS,
    ROUND(SUM(f.SALES), 2)                                  AS TOTAL_SALES,
    ROUND(SUM(f.SALES) / COUNT(DISTINCT f.ORDER_ID), 2)     AS AVG_ORDER_VALUE
FROM      FACT_SALES f
JOIN      DIM_DATE   d ON f.DATE_KEY = d.DATE_KEY
GROUP BY  d.YEAR
ORDER BY  d.YEAR;

-- ─────────────────────────────────────────────────────────────────────────────
-- QUERY 06: Regional Sales Performance
-- Business Question: Which region generates the most revenue and profit?
-- ─────────────────────────────────────────────────────────────────────────────
SELECT
    l.REGION,
    COUNT(DISTINCT f.ORDER_ID)                              AS ORDERS,
    ROUND(SUM(f.SALES), 2)                                  AS TOTAL_SALES,
    ROUND(SUM(f.PROFIT), 2)                                 AS TOTAL_PROFIT,
    ROUND((SUM(f.PROFIT) / SUM(f.SALES)) * 100, 2)          AS PROFIT_MARGIN_PCT,
    ROUND(SUM(f.SALES) / (SELECT SUM(SALES) FROM FACT_SALES) * 100, 2) AS SALES_SHARE_PCT
FROM      FACT_SALES   f
JOIN      DIM_LOCATION l ON f.LOCATION_KEY = l.LOCATION_KEY
GROUP BY  l.REGION
ORDER BY  TOTAL_SALES DESC;

-- ─────────────────────────────────────────────────────────────────────────────
-- QUERY 07: Category-wise Sales Contribution
-- Business Question: Which product category contributes the most?
-- Uses ROLLUP to also show the grand total row automatically.
-- ─────────────────────────────────────────────────────────────────────────────
SELECT
    NVL(p.CATEGORY, 'GRAND TOTAL')     AS CATEGORY,
    COUNT(DISTINCT f.ORDER_ID)          AS ORDERS,
    ROUND(SUM(f.SALES), 2)              AS TOTAL_SALES,
    ROUND(SUM(f.PROFIT), 2)             AS TOTAL_PROFIT,
    ROUND((SUM(f.PROFIT)/SUM(f.SALES))*100, 2)  AS PROFIT_MARGIN_PCT
FROM      FACT_SALES   f
JOIN      DIM_PRODUCT  p ON f.PRODUCT_KEY = p.PRODUCT_KEY
GROUP BY  ROLLUP(p.CATEGORY)
ORDER BY  TOTAL_SALES DESC NULLS LAST;

-- ─────────────────────────────────────────────────────────────────────────────
-- QUERY 08: Sub-Category Sales and Profit
-- Business Question: Which sub-categories are profitable vs loss-making?
-- ─────────────────────────────────────────────────────────────────────────────
SELECT
    p.CATEGORY,
    p.SUB_CATEGORY,
    ROUND(SUM(f.SALES), 2)              AS TOTAL_SALES,
    ROUND(SUM(f.PROFIT), 2)             AS TOTAL_PROFIT,
    ROUND((SUM(f.PROFIT)/SUM(f.SALES))*100, 2) AS PROFIT_MARGIN_PCT,
    CASE
        WHEN SUM(f.PROFIT) > 0 THEN 'Profitable'
        WHEN SUM(f.PROFIT) = 0 THEN 'Break-Even'
        ELSE 'Loss-Making'
    END                                 AS PROFITABILITY_STATUS
FROM      FACT_SALES  f
JOIN      DIM_PRODUCT p ON f.PRODUCT_KEY = p.PRODUCT_KEY
GROUP BY  p.CATEGORY, p.SUB_CATEGORY
ORDER BY  TOTAL_SALES DESC;

-- ─────────────────────────────────────────────────────────────────────────────
-- QUERY 09: Top 10 Products by Total Sales
-- Business Question: Which 10 products generate the highest revenue?
-- Uses ROWNUM to limit results (Oracle does not support LIMIT like MySQL).
-- ─────────────────────────────────────────────────────────────────────────────
SELECT *
FROM (
    SELECT
        p.PRODUCT_NAME,
        p.CATEGORY,
        p.SUB_CATEGORY,
        ROUND(SUM(f.SALES), 2)   AS TOTAL_SALES,
        ROUND(SUM(f.PROFIT), 2)  AS TOTAL_PROFIT,
        SUM(f.QUANTITY)          AS TOTAL_QTY
    FROM      FACT_SALES  f
    JOIN      DIM_PRODUCT p ON f.PRODUCT_KEY = p.PRODUCT_KEY
    GROUP BY  p.PRODUCT_NAME, p.CATEGORY, p.SUB_CATEGORY
    ORDER BY  TOTAL_SALES DESC
)
WHERE ROWNUM <= 10;

-- ─────────────────────────────────────────────────────────────────────────────
-- QUERY 10: Top 10 Products by Total Profit
-- Business Question: Revenue ≠ Profit. Which products are most profitable?
-- ─────────────────────────────────────────────────────────────────────────────
SELECT *
FROM (
    SELECT
        p.PRODUCT_NAME,
        p.CATEGORY,
        ROUND(SUM(f.SALES), 2)   AS TOTAL_SALES,
        ROUND(SUM(f.PROFIT), 2)  AS TOTAL_PROFIT,
        ROUND((SUM(f.PROFIT)/SUM(f.SALES))*100, 2) AS PROFIT_MARGIN_PCT
    FROM      FACT_SALES  f
    JOIN      DIM_PRODUCT p ON f.PRODUCT_KEY = p.PRODUCT_KEY
    GROUP BY  p.PRODUCT_NAME, p.CATEGORY
    ORDER BY  TOTAL_PROFIT DESC
)
WHERE ROWNUM <= 10;

-- ─────────────────────────────────────────────────────────────────────────────
-- QUERY 11: Highest Revenue Region (with RANK window function)
-- Business Question: Rank all regions by sales performance.
-- RANK() assigns the same rank to ties and skips the next number.
-- ─────────────────────────────────────────────────────────────────────────────
SELECT
    l.REGION,
    ROUND(SUM(f.SALES), 2)   AS TOTAL_SALES,
    RANK() OVER (ORDER BY SUM(f.SALES) DESC)        AS SALES_RANK,
    DENSE_RANK() OVER (ORDER BY SUM(f.PROFIT) DESC) AS PROFIT_DENSE_RANK
FROM      FACT_SALES   f
JOIN      DIM_LOCATION l ON f.LOCATION_KEY = l.LOCATION_KEY
GROUP BY  l.REGION
ORDER BY  SALES_RANK;

-- ─────────────────────────────────────────────────────────────────────────────
-- QUERY 12: Customer-wise Sales (Top 20 customers)
-- Business Question: Who are the most valuable customers?
-- ─────────────────────────────────────────────────────────────────────────────
SELECT *
FROM (
    SELECT
        c.CUSTOMER_ID,
        c.CUSTOMER_NAME,
        c.SEGMENT,
        COUNT(DISTINCT f.ORDER_ID)  AS ORDERS,
        ROUND(SUM(f.SALES), 2)      AS TOTAL_SALES,
        ROUND(SUM(f.PROFIT), 2)     AS TOTAL_PROFIT,
        RANK() OVER (ORDER BY SUM(f.SALES) DESC) AS CUSTOMER_RANK
    FROM      FACT_SALES    f
    JOIN      DIM_CUSTOMER  c ON f.CUSTOMER_KEY = c.CUSTOMER_KEY
    GROUP BY  c.CUSTOMER_ID, c.CUSTOMER_NAME, c.SEGMENT
    ORDER BY  TOTAL_SALES DESC
)
WHERE ROWNUM <= 20;

-- ─────────────────────────────────────────────────────────────────────────────
-- QUERY 13: Month-over-Month (MoM) Growth Percentage
-- Business Question: Is the business growing each month?
-- Uses LAG() to access the previous month's sales value.
-- LAG(col, 1) means "look 1 row back in the ordered window".
-- ─────────────────────────────────────────────────────────────────────────────
SELECT
    YEAR_MONTH,
    MONTHLY_SALES,
    PREV_MONTH_SALES,
    CASE
        WHEN PREV_MONTH_SALES IS NULL THEN NULL
        WHEN PREV_MONTH_SALES = 0     THEN NULL
        ELSE ROUND(((MONTHLY_SALES - PREV_MONTH_SALES) / PREV_MONTH_SALES) * 100, 2)
    END AS MOM_GROWTH_PCT
FROM (
    SELECT
        d.YEAR_MONTH,
        ROUND(SUM(f.SALES), 2)   AS MONTHLY_SALES,
        LAG(ROUND(SUM(f.SALES), 2)) OVER (ORDER BY d.YEAR_MONTH) AS PREV_MONTH_SALES
    FROM      FACT_SALES f
    JOIN      DIM_DATE   d ON f.DATE_KEY = d.DATE_KEY
    GROUP BY  d.YEAR_MONTH
)
ORDER BY YEAR_MONTH;

-- ─────────────────────────────────────────────────────────────────────────────
-- QUERY 14: Year-over-Year (YoY) Sales Growth
-- Business Question: What is the annual growth rate?
-- ─────────────────────────────────────────────────────────────────────────────
SELECT
    YEAR,
    TOTAL_SALES,
    PREV_YEAR_SALES,
    CASE
        WHEN PREV_YEAR_SALES IS NULL THEN 'N/A (Base Year)'
        ELSE ROUND(((TOTAL_SALES - PREV_YEAR_SALES) / PREV_YEAR_SALES) * 100, 2) || '%'
    END AS YOY_GROWTH_PCT
FROM (
    SELECT
        d.YEAR,
        ROUND(SUM(f.SALES), 2)  AS TOTAL_SALES,
        LAG(ROUND(SUM(f.SALES), 2)) OVER (ORDER BY d.YEAR) AS PREV_YEAR_SALES
    FROM      FACT_SALES f
    JOIN      DIM_DATE   d ON f.DATE_KEY = d.DATE_KEY
    GROUP BY  d.YEAR
)
ORDER BY YEAR;

-- ─────────────────────────────────────────────────────────────────────────────
-- QUERY 15: Running Total (Cumulative) Sales by Month
-- Business Question: What is the cumulative sales at the end of each month?
-- Uses SUM() OVER() — a window function that keeps a running total.
-- ─────────────────────────────────────────────────────────────────────────────
SELECT
    d.YEAR_MONTH,
    ROUND(SUM(f.SALES), 2)   AS MONTHLY_SALES,
    ROUND(SUM(SUM(f.SALES)) OVER (ORDER BY d.YEAR_MONTH
          ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW), 2) AS CUMULATIVE_SALES
FROM      FACT_SALES f
JOIN      DIM_DATE   d ON f.DATE_KEY = d.DATE_KEY
GROUP BY  d.YEAR_MONTH
ORDER BY  d.YEAR_MONTH;

-- ─────────────────────────────────────────────────────────────────────────────
-- QUERY 16: 3-Month Moving Average Sales
-- Business Question: What is the smoothed sales trend (removes seasonal noise)?
-- Uses AVG() OVER() with a sliding 3-row window.
-- ─────────────────────────────────────────────────────────────────────────────
SELECT
    d.YEAR_MONTH,
    ROUND(SUM(f.SALES), 2) AS MONTHLY_SALES,
    ROUND(
        AVG(SUM(f.SALES)) OVER (
            ORDER BY d.YEAR_MONTH
            ROWS BETWEEN 2 PRECEDING AND CURRENT ROW   -- window: current + 2 prior months
        ), 2
    ) AS MOVING_AVG_3M
FROM      FACT_SALES f
JOIN      DIM_DATE   d ON f.DATE_KEY = d.DATE_KEY
GROUP BY  d.YEAR_MONTH
ORDER BY  d.YEAR_MONTH;

-- ─────────────────────────────────────────────────────────────────────────────
-- QUERY 17: Category Contribution Percentage to Total Sales
-- Business Question: What percentage does each category contribute?
-- ─────────────────────────────────────────────────────────────────────────────
SELECT
    p.CATEGORY,
    ROUND(SUM(f.SALES), 2)  AS CATEGORY_SALES,
    ROUND(
        SUM(f.SALES) / SUM(SUM(f.SALES)) OVER () * 100, 2
    )                       AS CONTRIBUTION_PCT   -- Window function: total across all categories
FROM      FACT_SALES  f
JOIN      DIM_PRODUCT p ON f.PRODUCT_KEY = p.PRODUCT_KEY
GROUP BY  p.CATEGORY
ORDER BY  CATEGORY_SALES DESC;

-- ─────────────────────────────────────────────────────────────────────────────
-- QUERY 18: Sales and Profit by Discount Band
-- Business Question: Do discounts hurt profitability?
-- Uses CASE WHEN to classify each transaction into a discount band.
-- ─────────────────────────────────────────────────────────────────────────────
SELECT
    DISCOUNT_BAND,
    COUNT(*)                AS RECORDS,
    ROUND(SUM(SALES), 2)    AS TOTAL_SALES,
    ROUND(SUM(PROFIT), 2)   AS TOTAL_PROFIT,
    ROUND(AVG(PROFIT), 2)   AS AVG_PROFIT,
    SUM(CASE WHEN PROFIT < 0 THEN 1 ELSE 0 END) AS LOSS_ROWS,
    ROUND((SUM(PROFIT)/SUM(SALES))*100, 2)       AS PROFIT_MARGIN_PCT
FROM (
    SELECT
        SALES, PROFIT,
        CASE
            WHEN DISCOUNT = 0              THEN '1. No Discount (0%)'
            WHEN DISCOUNT BETWEEN 0.01 AND 0.10 THEN '2. Low (1-10%)'
            WHEN DISCOUNT BETWEEN 0.11 AND 0.20 THEN '3. Moderate (11-20%)'
            WHEN DISCOUNT BETWEEN 0.21 AND 0.30 THEN '4. High (21-30%)'
            WHEN DISCOUNT BETWEEN 0.31 AND 0.40 THEN '5. Very High (31-40%)'
            WHEN DISCOUNT BETWEEN 0.41 AND 0.50 THEN '6. Extreme (41-50%)'
            ELSE                                     '7. Destructive (51-80%)'
        END AS DISCOUNT_BAND
    FROM FACT_SALES
)
GROUP BY  DISCOUNT_BAND
ORDER BY  DISCOUNT_BAND;

-- ─────────────────────────────────────────────────────────────────────────────
-- QUERY 19: Product Sales Ranking using DENSE_RANK
-- Business Question: Rank every product by sales with no gaps in ranking.
-- DENSE_RANK vs RANK: If two products tie for rank 2, DENSE_RANK gives
-- the next product rank 3 (not 4). RANK would give 4.
-- ─────────────────────────────────────────────────────────────────────────────
SELECT
    PRODUCT_RANK,
    PRODUCT_NAME,
    CATEGORY,
    TOTAL_SALES,
    TOTAL_PROFIT
FROM (
    SELECT
        DENSE_RANK() OVER (ORDER BY SUM(f.SALES) DESC) AS PRODUCT_RANK,
        p.PRODUCT_NAME,
        p.CATEGORY,
        ROUND(SUM(f.SALES), 2)   AS TOTAL_SALES,
        ROUND(SUM(f.PROFIT), 2)  AS TOTAL_PROFIT
    FROM      FACT_SALES  f
    JOIN      DIM_PRODUCT p ON f.PRODUCT_KEY = p.PRODUCT_KEY
    GROUP BY  p.PRODUCT_NAME, p.CATEGORY
)
WHERE PRODUCT_RANK <= 15
ORDER BY PRODUCT_RANK;

-- ─────────────────────────────────────────────────────────────────────────────
-- QUERY 20: Profit by Product (Loss-Making Products)
-- Business Question: Which products are selling a lot but generating losses?
-- This is a critical business intelligence finding.
-- ─────────────────────────────────────────────────────────────────────────────
SELECT
    p.PRODUCT_NAME,
    p.CATEGORY,
    p.SUB_CATEGORY,
    ROUND(SUM(f.SALES), 2)   AS TOTAL_SALES,
    ROUND(SUM(f.PROFIT), 2)  AS TOTAL_PROFIT,
    ROUND((SUM(f.PROFIT)/SUM(f.SALES))*100, 2) AS PROFIT_MARGIN_PCT
FROM      FACT_SALES  f
JOIN      DIM_PRODUCT p ON f.PRODUCT_KEY = p.PRODUCT_KEY
GROUP BY  p.PRODUCT_NAME, p.CATEGORY, p.SUB_CATEGORY
HAVING    SUM(f.PROFIT) < 0        -- HAVING filters after GROUP BY (WHERE filters before)
ORDER BY  TOTAL_PROFIT ASC         -- Worst losses first
FETCH FIRST 15 ROWS ONLY;         -- Oracle 12c+ syntax (alternative to ROWNUM)

-- ─────────────────────────────────────────────────────────────────────────────
-- QUERY 21: Sales Performance by Customer Segment
-- Business Question: Which segment has the highest revenue and best margins?
-- ─────────────────────────────────────────────────────────────────────────────
SELECT
    c.SEGMENT,
    COUNT(DISTINCT c.CUSTOMER_KEY)                        AS CUSTOMERS,
    COUNT(DISTINCT f.ORDER_ID)                            AS ORDERS,
    ROUND(SUM(f.SALES), 2)                                AS TOTAL_SALES,
    ROUND(SUM(f.PROFIT), 2)                               AS TOTAL_PROFIT,
    ROUND((SUM(f.PROFIT)/SUM(f.SALES))*100, 2)            AS PROFIT_MARGIN_PCT,
    ROUND(SUM(f.SALES) / COUNT(DISTINCT f.ORDER_ID), 2)   AS AVG_ORDER_VALUE
FROM      FACT_SALES   f
JOIN      DIM_CUSTOMER c ON f.CUSTOMER_KEY = c.CUSTOMER_KEY
GROUP BY  c.SEGMENT
ORDER BY  TOTAL_SALES DESC;

-- ─────────────────────────────────────────────────────────────────────────────
-- QUERY 22: Sales by Ship Mode
-- Business Question: Which shipping method is most used and most profitable?
-- ─────────────────────────────────────────────────────────────────────────────
SELECT
    s.SHIP_MODE_NAME,
    COUNT(*)                                              AS LINE_ITEMS,
    COUNT(DISTINCT f.ORDER_ID)                            AS ORDERS,
    ROUND(SUM(f.SALES), 2)                                AS TOTAL_SALES,
    ROUND(SUM(f.PROFIT), 2)                               AS TOTAL_PROFIT,
    ROUND(AVG(f.SHIP_LEAD_TIME), 1)                       AS AVG_LEAD_TIME_DAYS,
    ROUND(COUNT(*) / (SELECT COUNT(*) FROM FACT_SALES) * 100, 2) AS PCT_OF_ORDERS
FROM      FACT_SALES    f
JOIN      DIM_SHIP_MODE s ON f.SHIP_MODE_KEY = s.SHIP_MODE_KEY
GROUP BY  s.SHIP_MODE_NAME
ORDER BY  TOTAL_SALES DESC;

-- ─────────────────────────────────────────────────────────────────────────────
-- QUERY 23: Regional Sales Comparison with Grand Total (ROLLUP)
-- Business Question: What share of total sales does each region contribute?
-- ─────────────────────────────────────────────────────────────────────────────
SELECT
    NVL(l.REGION, 'ALL REGIONS')        AS REGION,
    ROUND(SUM(f.SALES), 2)              AS TOTAL_SALES,
    ROUND(SUM(f.PROFIT), 2)             AS TOTAL_PROFIT,
    COUNT(DISTINCT f.ORDER_ID)          AS ORDERS
FROM      FACT_SALES   f
JOIN      DIM_LOCATION l ON f.LOCATION_KEY = l.LOCATION_KEY
GROUP BY  ROLLUP(l.REGION)
ORDER BY  TOTAL_SALES DESC NULLS LAST;

-- ─────────────────────────────────────────────────────────────────────────────
-- QUERY 24: State-wise Sales (Top 15 States)
-- Business Question: Which US states generate the most revenue?
-- ─────────────────────────────────────────────────────────────────────────────
SELECT *
FROM (
    SELECT
        l.STATE,
        l.REGION,
        COUNT(DISTINCT f.ORDER_ID)  AS ORDERS,
        ROUND(SUM(f.SALES), 2)      AS TOTAL_SALES,
        ROUND(SUM(f.PROFIT), 2)     AS TOTAL_PROFIT,
        ROW_NUMBER() OVER (ORDER BY SUM(f.SALES) DESC) AS STATE_RANK
    FROM      FACT_SALES   f
    JOIN      DIM_LOCATION l ON f.LOCATION_KEY = l.LOCATION_KEY
    GROUP BY  l.STATE, l.REGION
)
WHERE STATE_RANK <= 15
ORDER BY STATE_RANK;

-- ─────────────────────────────────────────────────────────────────────────────
-- QUERY 25: Quarterly Sales Analysis
-- Business Question: Which quarter is seasonally strongest?
-- ─────────────────────────────────────────────────────────────────────────────
SELECT
    d.YEAR,
    d.QUARTER,
    'Q' || d.QUARTER                    AS QUARTER_LABEL,
    COUNT(DISTINCT f.ORDER_ID)          AS ORDERS,
    ROUND(SUM(f.SALES), 2)              AS QUARTERLY_SALES,
    ROUND(SUM(f.PROFIT), 2)             AS QUARTERLY_PROFIT,
    ROUND((SUM(f.PROFIT)/SUM(f.SALES))*100, 2) AS PROFIT_MARGIN_PCT,
    -- Rank each quarter WITHIN its year
    RANK() OVER (PARTITION BY d.YEAR ORDER BY SUM(f.SALES) DESC) AS QTR_RANK_IN_YEAR
FROM      FACT_SALES f
JOIN      DIM_DATE   d ON f.DATE_KEY = d.DATE_KEY
GROUP BY  d.YEAR, d.QUARTER
ORDER BY  d.YEAR, d.QUARTER;

PROMPT ============================================================
PROMPT  03_sales_queries.sql — 25 queries ready to execute
PROMPT ============================================================
