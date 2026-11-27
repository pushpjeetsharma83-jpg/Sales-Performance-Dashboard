# Oracle SQL Database Schema & Execution Guide

## 1. Star Schema Explained in Simple Terms

Instead of keeping all 9,994 rows in one giant flat table like a CSV file, I organized the Oracle database using a **Star Schema**. A Star Schema splits the data into two kinds of tables:

1. **Fact Table (`FACT_SALES` — 9,994 rows):**
   - Sits at the center of the schema.
   - Stores **numerical measurements**: `SALES`, `PROFIT`, `QUANTITY`, `DISCOUNT`, and `SHIP_LEAD_TIME`.
   - Connects to the surrounding tables using **Foreign Keys (FK)**.
2. **Dimension Tables (5 tables around the center):**
   - Store descriptive details (**WHO, WHAT, WHERE, WHEN, HOW**):
     - `DIM_DATE` (1,433 rows): *When* the order was placed or shipped (`YEAR`, `QUARTER`, `MONTH_NAME`, `YEAR_MONTH`).
     - `DIM_CUSTOMER` (793 rows): *Who* placed the order (`CUSTOMER_ID`, `CUSTOMER_NAME`, `SEGMENT`).
     - `DIM_PRODUCT` (1,862 rows): *What* was sold (`PRODUCT_ID`, `PRODUCT_NAME`, `CATEGORY`, `SUB_CATEGORY`).
     - `DIM_LOCATION` (604 rows): *Where* it was delivered (`REGION`, `COUNTRY`, `STATE`, `CITY`, `POSTAL_CODE`).
     - `DIM_SHIP_MODE` (4 rows): *How* it was shipped (`SHIP_MODE_NAME`).

### Table Relationships (1:N)
Every dimension table has a **One-to-Many (1:N)** relationship with `FACT_SALES`:
- One customer can have many sales line items (`DIM_CUSTOMER.CUSTOMER_KEY` → `FACT_SALES.CUSTOMER_KEY`).
- One product can appear in many sales line items (`DIM_PRODUCT.PRODUCT_KEY` → `FACT_SALES.PRODUCT_KEY`).
- One city-state location can receive many sales (`DIM_LOCATION.LOCATION_KEY` → `FACT_SALES.LOCATION_KEY`).
- One date can have many orders (`DIM_DATE.DATE_KEY` → `FACT_SALES.DATE_KEY` and `SHIP_DATE_KEY`).
- One shipping mode applies to many sales (`DIM_SHIP_MODE.SHIP_MODE_KEY` → `FACT_SALES.SHIP_MODE_KEY`).

![Star Schema ER Diagram](er_diagram.png)

---

## 2. Oracle SQL vs. MySQL Syntax (Quick Viva Reference)

| Feature | MySQL Syntax (Not Used) | Oracle SQL Syntax (Used Here) |
|:--------|:------------------------|:------------------------------|
| Auto-increment ID | `AUTO_INCREMENT` | `CREATE SEQUENCE` |
| Drop if exists | `DROP TABLE IF EXISTS` | `BEGIN EXECUTE IMMEDIATE 'DROP TABLE ...'; EXCEPTION WHEN OTHERS THEN NULL; END;` |
| String type | `VARCHAR(n)` | `VARCHAR2(n)` |
| Numeric type | `DECIMAL(12,4)` / `INT` | `NUMBER(12,4)` / `NUMBER(10)` |
| Null replacement | `IFNULL(col, 'val')` | `NVL(col, 'val')` |
| Row limiting | `LIMIT 10` | `WHERE ROWNUM <= 10` or `FETCH FIRST 15 ROWS ONLY` |
| Date conversion | `STR_TO_DATE(...)` | `TO_DATE('08-NOV-2017','DD-MON-YYYY')` |

---

## 3. How to Run the Scripts in Oracle SQL Developer

> [!NOTE]
> Oracle Database is not installed in this local environment, so I wrote and checked the scripts offline against `cleaned_sales.csv`. To run them on your own machine with **Oracle Database XE / Free** and **Oracle SQL Developer**, follow these steps:

1. **Open Oracle SQL Developer** and connect to your Oracle user/schema (for example, `HR`, `SYSTEM`, or a new `SALES_DW` user).
2. **Step 1 — Create Tables, Constraints, Sequences & Indexes:**
   - Open `SQL/01_create_tables.sql`.
   - Press **F5** (*Run Script*) and confirm all 6 tables (`DIM_DATE`, `DIM_CUSTOMER`, `DIM_PRODUCT`, `DIM_LOCATION`, `DIM_SHIP_MODE`, `FACT_SALES`) are created.
3. **Step 2 — Load Data:**
   - Open `SQL/02_insert_data.sql` (14,690 `INSERT` statements generated from `Dataset/processed/cleaned_sales.csv`).
   - Press **F5** (*Run Script*) and wait about 30–60 seconds for all commits to finish.
4. **Step 3 — Create Power BI Views:**
   - Open `SQL/04_create_views.sql` and press **F5** to create the 6 `VW_*` views.
5. **Step 4 — Validate Totals:**
   - Open `SQL/05_validation_queries.sql` and press **F5**.
   - Check that every test shows **`PASS`** (Total Rows = `9,994`, Total Sales = `2297200.86`, Total Profit = `286397.02`, Orphan Foreign Keys = `0`).
6. **Step 5 — Explore Analytical Queries:**
   - Open `SQL/03_sales_queries.sql`, select any of the 25 queries, and press **Ctrl + Enter** (*Run Statement*) to view the output.
