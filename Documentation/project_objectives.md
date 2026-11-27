# Project Objectives: Sales Performance Analytics

## 1. Main Objective
The main goal of my project is to turn raw retail sales data from Kaggle into clear business insights and an interactive dashboard using **Python (Pandas, NumPy, Matplotlib, Seaborn)**, **Oracle SQL**, and **Power BI**.

---

## 2. Step-by-Step Technical Objectives

### A. Phase 1 & 2: Dataset Selection and Inspection
- Choose a genuine retail sales dataset from Kaggle with order, customer, product, regional, and financial columns.
- Keep the original raw CSV untouched inside `Dataset/raw/`.
- Inspect all columns, data types, missing values, and duplicates before writing any cleaning code.

### B. Phase 3: Python Data Cleaning and Exploratory Data Analysis (EDA)
- Load and clean the transaction data using `pandas` and `numpy`.
- Fix data types (dates, integers, nullable postal codes) and document any missing values without inventing fake numbers.
- Keep legitimate negative-profit transactions so I can study how discounts affect profitability.
- Save exploratory charts (monthly trends, regional sales, category breakdown, top 10 products, discount vs. profit, correlation heatmap) in `Python/visualizations/`.
- Export the cleaned dataset to `Dataset/processed/cleaned_sales.csv`.

### C. Phase 4 & 5: Oracle SQL Database and Analytical Queries
- Design a Star Schema with a central fact table (`FACT_SALES`) and five dimension tables (`DIM_DATE`, `DIM_CUSTOMER`, `DIM_PRODUCT`, `DIM_LOCATION`, `DIM_SHIP_MODE`).
- Apply Primary Keys (`PK`), Foreign Keys (`FK`), `NOT NULL`, `UNIQUE`, and `CHECK` constraints.
- Write 25 Oracle-compatible SQL queries using:
  - Aggregate functions (`SUM`, `COUNT`, `AVG`)
  - Window functions (`RANK()`, `DENSE_RANK()`, `ROW_NUMBER()`, `LAG()`, `SUM() OVER()`, `AVG() OVER()`)
  - Grouping and conditional logic (`GROUP BY`, `HAVING`, `ROLLUP`, `CASE WHEN`)
  - Subqueries and inline views
- Create reusable SQL views (`VW_SALES_MASTER`, `VW_MONTHLY_SALES_TREND`, `VW_REGIONAL_PERFORMANCE`, `VW_CATEGORY_PERFORMANCE`, `VW_PRODUCT_PERFORMANCE`, `VW_CUSTOMER_SUMMARY`) for Power BI.
- Write validation queries to confirm Oracle totals match Python results.

### D. Phase 6 & 7: Power BI Dashboard and Reconciliation
- Set up a Star Schema data model with One-to-Many (`*:1`) single-direction relationships.
- Write DAX measures for Total Sales, Total Profit, Profit Margin %, Total Orders, Average Order Value, Total Quantity, YoY/MoM Growth, and Regional Share.
- Build a clean dashboard with a dark navy header, light grey background, interactive slicers (Order Date, Region, Category, Segment), 6 KPI cards, and 7 charts.
- Reconcile all numbers across Python, Oracle SQL, and Power BI.

### E. Phase 8, 9 & 10: Documentation, GitHub, and Viva Preparation
- Write a complete project report for college submission at ABES Engineering College.
- Prepare a 10–12 slide presentation outline.
- Put together 25 technical viva Q&As and 10 placement interview questions based on this project.
- Organize a clean GitHub repository with a clear `README.md`.
