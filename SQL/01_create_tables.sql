-- =============================================================================
--  FILE    : 01_create_tables.sql
--  PROJECT : Sales Performance Dashboard
--  PURPOSE : Create the Star Schema for sales analytics in Oracle Database.
--
--  SCHEMA OVERVIEW (Star Schema):
--  ┌────────────────┐     ┌────────────────┐     ┌────────────────┐
--  │  DIM_CUSTOMER  │     │   DIM_PRODUCT  │     │  DIM_LOCATION  │
--  │  (793 rows)    │     │  (1862 rows)   │     │  (604 rows)    │
--  └───────┬────────┘     └───────┬────────┘     └───────┬────────┘
--          │FK                    │FK                     │FK
--          │            ┌─────────▼─────────┐            │
--          └────────────►   FACT_SALES       ◄────────────┘
--                       │   (9994 rows)      │
--          ┌────────────►                   ◄────────────┐
--          │FK           └─────────┬─────────┘           │FK
--          │                       │FK                    │
--  ┌───────┴────────┐     ┌────────▼───────┐    ┌────────┴───────┐
--  │   DIM_DATE     │     │  DIM_SHIP_MODE │    │  (future use)  │
--  │  (1236 rows)   │     │   (4 rows)     │    │                │
--  └────────────────┘     └────────────────┘    └────────────────┘
--
--  WHY STAR SCHEMA? (Beginner explanation)
--  ----------------------------------------
--  A Star Schema splits data into two types of tables:
--    1. FACT TABLE   : Stores measurable business events (each sale = one row).
--                     Contains numbers like Sales, Profit, Quantity.
--    2. DIMENSION TABLES : Describe WHO, WHAT, WHERE, WHEN.
--                     Contain descriptive text like Customer Name, Region.
--  This design makes SQL aggregation queries very fast.
--
--  HOW TO RUN THIS FILE:
--  1. Open Oracle SQL Developer.
--  2. Connect to your Oracle Database.
--  3. Open this file (File → Open).
--  4. Click "Run Script" (F5) — NOT "Run Statement" (Ctrl+Enter).
-- =============================================================================

-- ─────────────────────────────────────────────────────────────────────────────
-- SAFETY: Drop tables if they exist (run in dependency order — fact first)
-- ─────────────────────────────────────────────────────────────────────────────
-- Oracle does not support "DROP TABLE IF EXISTS" (that is MySQL syntax).
-- We use an anonymous PL/SQL block to silently ignore "table does not exist".

BEGIN EXECUTE IMMEDIATE 'DROP TABLE FACT_SALES';     EXCEPTION WHEN OTHERS THEN NULL; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP TABLE DIM_DATE';       EXCEPTION WHEN OTHERS THEN NULL; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP TABLE DIM_CUSTOMER';   EXCEPTION WHEN OTHERS THEN NULL; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP TABLE DIM_PRODUCT';    EXCEPTION WHEN OTHERS THEN NULL; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP TABLE DIM_LOCATION';   EXCEPTION WHEN OTHERS THEN NULL; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP TABLE DIM_SHIP_MODE';  EXCEPTION WHEN OTHERS THEN NULL; END;
/

-- =============================================================================
-- DIMENSION TABLE 1: DIM_DATE
-- PURPOSE : Stores every unique Order Date with broken-out time attributes.
--           This avoids repeatedly extracting year/month in every query.
-- ROWS    : One row per unique order date (1,236 dates in this dataset).
-- =============================================================================
CREATE TABLE DIM_DATE (
    DATE_KEY        NUMBER(8)       NOT NULL,   -- Surrogate key: YYYYMMDD format (e.g. 20170801)
    FULL_DATE       DATE            NOT NULL,   -- Actual Oracle DATE value
    DAY_OF_MONTH    NUMBER(2)       NOT NULL,   -- 1 to 31
    MONTH_NUM       NUMBER(2)       NOT NULL,   -- 1 (Jan) to 12 (Dec)
    MONTH_NAME      VARCHAR2(10)    NOT NULL,   -- 'January', 'February', …
    QUARTER         NUMBER(1)       NOT NULL,   -- 1 to 4
    YEAR            NUMBER(4)       NOT NULL,   -- 2015, 2016, 2017, 2018
    DAY_OF_WEEK     NUMBER(1)       NOT NULL,   -- 1 (Sunday) to 7 (Saturday) in Oracle
    DAY_NAME        VARCHAR2(10)    NOT NULL,   -- 'Monday', 'Tuesday', …
    IS_WEEKEND      NUMBER(1)       DEFAULT 0,  -- 1 = Saturday or Sunday, 0 = Weekday
    YEAR_MONTH      VARCHAR2(8)     NOT NULL,   -- 'YYYY-MM' e.g. '2017-08' (for grouping)
    --
    CONSTRAINT PK_DIM_DATE          PRIMARY KEY (DATE_KEY),
    CONSTRAINT CHK_DATE_MONTH       CHECK (MONTH_NUM BETWEEN 1 AND 12),
    CONSTRAINT CHK_DATE_QUARTER     CHECK (QUARTER BETWEEN 1 AND 4),
    CONSTRAINT CHK_DATE_YEAR        CHECK (YEAR BETWEEN 2010 AND 2030),
    CONSTRAINT CHK_DATE_WEEKEND     CHECK (IS_WEEKEND IN (0, 1))
);

COMMENT ON TABLE  DIM_DATE             IS 'Date dimension: one row per unique order date in the dataset.';
COMMENT ON COLUMN DIM_DATE.DATE_KEY    IS 'Surrogate primary key in YYYYMMDD integer format.';
COMMENT ON COLUMN DIM_DATE.YEAR_MONTH  IS 'Formatted as YYYY-MM for monthly grouping in queries.';

-- =============================================================================
-- DIMENSION TABLE 2: DIM_CUSTOMER
-- PURPOSE : Stores unique customer information.
-- ROWS    : 793 unique customers in this dataset.
-- =============================================================================
CREATE TABLE DIM_CUSTOMER (
    CUSTOMER_KEY    NUMBER(10)      NOT NULL,   -- Surrogate key (auto-generated)
    CUSTOMER_ID     VARCHAR2(10)    NOT NULL,   -- Business key from dataset e.g. 'CG-12520'
    CUSTOMER_NAME   VARCHAR2(30)    NOT NULL,   -- Full name e.g. 'Claire Gute'
    SEGMENT         VARCHAR2(15)    NOT NULL,   -- 'Consumer', 'Corporate', 'Home Office'
    --
    CONSTRAINT PK_DIM_CUSTOMER      PRIMARY KEY (CUSTOMER_KEY),
    CONSTRAINT UQ_CUSTOMER_ID       UNIQUE (CUSTOMER_ID),
    CONSTRAINT CHK_CUSTOMER_SEG     CHECK (SEGMENT IN ('Consumer','Corporate','Home Office'))
);

COMMENT ON TABLE  DIM_CUSTOMER              IS 'Customer dimension: one row per unique customer.';
COMMENT ON COLUMN DIM_CUSTOMER.CUSTOMER_ID  IS 'Original business key from the Superstore dataset.';
COMMENT ON COLUMN DIM_CUSTOMER.SEGMENT      IS 'Business segment: Consumer, Corporate, or Home Office.';

-- =============================================================================
-- DIMENSION TABLE 3: DIM_PRODUCT
-- PURPOSE : Stores unique product information.
-- ROWS    : 1,862 unique products.
-- =============================================================================
CREATE TABLE DIM_PRODUCT (
    PRODUCT_KEY     NUMBER(10)      NOT NULL,   -- Surrogate key
    PRODUCT_ID      VARCHAR2(20)    NOT NULL,   -- Business key e.g. 'FUR-BO-10001798'
    PRODUCT_NAME    VARCHAR2(130)   NOT NULL,   -- Full product description (max 127 chars in data)
    CATEGORY        VARCHAR2(20)    NOT NULL,   -- 'Furniture', 'Office Supplies', 'Technology'
    SUB_CATEGORY    VARCHAR2(20)    NOT NULL,   -- e.g. 'Chairs', 'Phones', 'Binders'
    --
    CONSTRAINT PK_DIM_PRODUCT       PRIMARY KEY (PRODUCT_KEY),
    CONSTRAINT UQ_PRODUCT_ID        UNIQUE (PRODUCT_ID),
    CONSTRAINT CHK_PRODUCT_CAT      CHECK (CATEGORY IN ('Furniture','Office Supplies','Technology'))
);

COMMENT ON TABLE  DIM_PRODUCT               IS 'Product dimension: one row per unique product SKU.';
COMMENT ON COLUMN DIM_PRODUCT.PRODUCT_ID    IS 'Original business key. Format: CAT-SUBCAT-NUMBER.';
COMMENT ON COLUMN DIM_PRODUCT.CATEGORY      IS 'High-level category: Furniture, Office Supplies, Technology.';

-- =============================================================================
-- DIMENSION TABLE 4: DIM_LOCATION
-- PURPOSE : Stores unique delivery locations (City + State combinations).
-- ROWS    : 604 unique city-state combinations.
-- =============================================================================
CREATE TABLE DIM_LOCATION (
    LOCATION_KEY    NUMBER(10)      NOT NULL,   -- Surrogate key
    REGION          VARCHAR2(10)    NOT NULL,   -- 'West', 'East', 'Central', 'South'
    COUNTRY         VARCHAR2(20)    DEFAULT 'United States',  -- All rows are USA
    STATE           VARCHAR2(25)    NOT NULL,   -- e.g. 'California', 'New York'
    CITY            VARCHAR2(25)    NOT NULL,   -- e.g. 'Los Angeles', 'Henderson'
    POSTAL_CODE     NUMBER(5),                  -- Nullable (11 Vermont rows have no ZIP)
    --
    CONSTRAINT PK_DIM_LOCATION      PRIMARY KEY (LOCATION_KEY),
    CONSTRAINT UQ_LOCATION_CITYSTATE UNIQUE (CITY, STATE),
    CONSTRAINT CHK_LOCATION_REGION  CHECK (REGION IN ('West','East','Central','South'))
);

COMMENT ON TABLE  DIM_LOCATION              IS 'Location dimension: one row per unique city-state pair.';
COMMENT ON COLUMN DIM_LOCATION.POSTAL_CODE  IS 'ZIP code. NULL for Vermont rows (known upstream data issue).';
COMMENT ON COLUMN DIM_LOCATION.REGION       IS 'US sales region: West, East, Central, South.';

-- =============================================================================
-- DIMENSION TABLE 5: DIM_SHIP_MODE
-- PURPOSE : Small lookup table for the 4 shipping modes.
-- ROWS    : 4 rows only.
-- =============================================================================
CREATE TABLE DIM_SHIP_MODE (
    SHIP_MODE_KEY   NUMBER(2)       NOT NULL,   -- Surrogate key (1–4)
    SHIP_MODE_NAME  VARCHAR2(20)    NOT NULL,   -- 'Standard Class', 'Second Class', etc.
    --
    CONSTRAINT PK_DIM_SHIP_MODE     PRIMARY KEY (SHIP_MODE_KEY),
    CONSTRAINT UQ_SHIP_MODE_NAME    UNIQUE (SHIP_MODE_NAME)
);

COMMENT ON TABLE  DIM_SHIP_MODE             IS 'Shipping mode dimension: 4 possible values.';

-- =============================================================================
-- FACT TABLE: FACT_SALES
-- PURPOSE : Central fact table storing every sales line item (one row per row
--           in the original Superstore dataset). Contains all measurable
--           business metrics (Sales, Profit, Quantity, Discount).
-- ROWS    : 9,994 rows.
-- FOREIGN KEYS: Reference all five dimension tables.
-- =============================================================================
CREATE TABLE FACT_SALES (
    FACT_KEY            NUMBER(10)      NOT NULL,   -- Surrogate primary key
    -- ── Foreign Keys (links to dimension tables) ──────────────────────────────
    DATE_KEY            NUMBER(8)       NOT NULL,   -- → DIM_DATE.DATE_KEY
    SHIP_DATE_KEY       NUMBER(8),                  -- → DIM_DATE.DATE_KEY (ship date)
    CUSTOMER_KEY        NUMBER(10)      NOT NULL,   -- → DIM_CUSTOMER.CUSTOMER_KEY
    PRODUCT_KEY         NUMBER(10)      NOT NULL,   -- → DIM_PRODUCT.PRODUCT_KEY
    LOCATION_KEY        NUMBER(10)      NOT NULL,   -- → DIM_LOCATION.LOCATION_KEY
    SHIP_MODE_KEY       NUMBER(2)       NOT NULL,   -- → DIM_SHIP_MODE.SHIP_MODE_KEY
    -- ── Business Keys (kept for traceability) ────────────────────────────────
    ROW_ID              NUMBER(5)       NOT NULL,   -- Original row identifier (1–9994)
    ORDER_ID            VARCHAR2(20)    NOT NULL,   -- Business order ID e.g. 'CA-2017-152156'
    -- ── Measures (the actual numbers we analyse) ──────────────────────────────
    SALES               NUMBER(12,4)    NOT NULL,   -- Revenue in USD. Always > 0.
    QUANTITY            NUMBER(3)       NOT NULL,   -- Units sold (1–14).
    DISCOUNT            NUMBER(5,4)     NOT NULL,   -- Discount rate (0.0000 to 0.8000).
    PROFIT              NUMBER(12,4)    NOT NULL,   -- Net profit. CAN BE NEGATIVE (losses).
    SHIP_LEAD_TIME      NUMBER(3)       NOT NULL,   -- Days between Order Date and Ship Date.
    IS_RETURNED         NUMBER(1)       DEFAULT 0,  -- 1 if this order was returned, else 0.
    PROFIT_MARGIN_PCT   NUMBER(8,2),                -- (Profit / Sales) × 100, rounded to 2dp.
    -- ── Constraints ──────────────────────────────────────────────────────────
    CONSTRAINT PK_FACT_SALES        PRIMARY KEY (FACT_KEY),
    CONSTRAINT FK_FACT_DATE         FOREIGN KEY (DATE_KEY)       REFERENCES DIM_DATE(DATE_KEY),
    CONSTRAINT FK_FACT_SHIP_DATE    FOREIGN KEY (SHIP_DATE_KEY)  REFERENCES DIM_DATE(DATE_KEY),
    CONSTRAINT FK_FACT_CUSTOMER     FOREIGN KEY (CUSTOMER_KEY)   REFERENCES DIM_CUSTOMER(CUSTOMER_KEY),
    CONSTRAINT FK_FACT_PRODUCT      FOREIGN KEY (PRODUCT_KEY)    REFERENCES DIM_PRODUCT(PRODUCT_KEY),
    CONSTRAINT FK_FACT_LOCATION     FOREIGN KEY (LOCATION_KEY)   REFERENCES DIM_LOCATION(LOCATION_KEY),
    CONSTRAINT FK_FACT_SHIP_MODE    FOREIGN KEY (SHIP_MODE_KEY)  REFERENCES DIM_SHIP_MODE(SHIP_MODE_KEY),
    CONSTRAINT CHK_FACT_SALES       CHECK (SALES > 0),
    CONSTRAINT CHK_FACT_QUANTITY    CHECK (QUANTITY BETWEEN 1 AND 100),
    CONSTRAINT CHK_FACT_DISCOUNT    CHECK (DISCOUNT BETWEEN 0 AND 1),
    CONSTRAINT CHK_FACT_RETURNED    CHECK (IS_RETURNED IN (0, 1)),
    CONSTRAINT CHK_FACT_LEADTIME    CHECK (SHIP_LEAD_TIME >= 0)
);

COMMENT ON TABLE  FACT_SALES                IS 'Central fact table: one row per order line item (9,994 rows).';
COMMENT ON COLUMN FACT_SALES.SALES          IS 'Revenue USD. Benchmark total = $2,297,200.86.';
COMMENT ON COLUMN FACT_SALES.PROFIT         IS 'Net profit USD. Can be negative (discount-induced losses).';
COMMENT ON COLUMN FACT_SALES.DISCOUNT       IS 'Stored as decimal: 0.20 means 20% discount.';
COMMENT ON COLUMN FACT_SALES.IS_RETURNED    IS '1 if the order was in the Returns table, else 0.';

-- =============================================================================
-- SEQUENCES (Oracle auto-increment equivalent)
-- Oracle does not have AUTO_INCREMENT. We use SEQUENCES + DEFAULT.
-- =============================================================================
BEGIN EXECUTE IMMEDIATE 'DROP SEQUENCE SEQ_CUSTOMER_KEY'; EXCEPTION WHEN OTHERS THEN NULL; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP SEQUENCE SEQ_PRODUCT_KEY';  EXCEPTION WHEN OTHERS THEN NULL; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP SEQUENCE SEQ_LOCATION_KEY'; EXCEPTION WHEN OTHERS THEN NULL; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP SEQUENCE SEQ_FACT_KEY';     EXCEPTION WHEN OTHERS THEN NULL; END;
/

CREATE SEQUENCE SEQ_CUSTOMER_KEY START WITH 1 INCREMENT BY 1 NOCACHE NOCYCLE;
CREATE SEQUENCE SEQ_PRODUCT_KEY  START WITH 1 INCREMENT BY 1 NOCACHE NOCYCLE;
CREATE SEQUENCE SEQ_LOCATION_KEY START WITH 1 INCREMENT BY 1 NOCACHE NOCYCLE;
CREATE SEQUENCE SEQ_FACT_KEY     START WITH 1 INCREMENT BY 1 NOCACHE NOCYCLE;

-- =============================================================================
-- INDEXES (for query performance on large datasets)
-- =============================================================================
CREATE INDEX IDX_FACT_DATE       ON FACT_SALES(DATE_KEY);
CREATE INDEX IDX_FACT_CUSTOMER   ON FACT_SALES(CUSTOMER_KEY);
CREATE INDEX IDX_FACT_PRODUCT    ON FACT_SALES(PRODUCT_KEY);
CREATE INDEX IDX_FACT_LOCATION   ON FACT_SALES(LOCATION_KEY);
CREATE INDEX IDX_FACT_ORDER_ID   ON FACT_SALES(ORDER_ID);
CREATE INDEX IDX_FACT_YEAR       ON FACT_SALES(DATE_KEY, SALES);

-- Verification: list created tables
SELECT TABLE_NAME, NUM_ROWS
FROM   USER_TABLES
WHERE  TABLE_NAME IN ('DIM_DATE','DIM_CUSTOMER','DIM_PRODUCT','DIM_LOCATION','DIM_SHIP_MODE','FACT_SALES')
ORDER BY TABLE_NAME;

PROMPT ============================================================
PROMPT  01_create_tables.sql COMPLETE — 5 tables + sequences created
PROMPT ============================================================
