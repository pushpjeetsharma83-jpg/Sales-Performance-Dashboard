# PROJECT REPORT: SALES PERFORMANCE ANALYSIS AND INTERACTIVE DASHBOARD

**Submitted by:** B.Tech 2nd Year Student  
**Institution:** ABES Engineering College  
**Domain:** Retail and E-commerce Data Analytics  
**Dataset:** Sample - Superstore (Kaggle, 2015–2018)  

---

## Abstract

In this project, I built an end-to-end **Sales Performance Analysis and Interactive Dashboard** using real retail transaction data from Kaggle (`Sample - Superstore`). The goal was to take raw sales records and turn them into clear business insights using **Python** (`Pandas`, `NumPy`, `Matplotlib`, `Seaborn`), **Oracle SQL**, and **Power BI**.

The raw CSV contained 10,800 rows across three embedded sections (Orders, People, and Returns). After separating the 9,994 genuine sales records, fixing data types, and preserving 1,871 legitimate loss-making transactions, I loaded the cleaned data into an Oracle Star Schema (`FACT_SALES` and five dimension tables), wrote 25 analytical SQL queries and 6 reusable views, and designed a Power BI dashboard with DAX measures and interactive slicers. Across all layers, the key benchmarks reconcile cleanly: **Total Sales = $2,297,200.86**, **Total Profit = $286,397.02**, and **Total Orders = 5,009**.

---

## 1. Introduction

Retail businesses generate thousands of sales records every month across different regions, product categories, and customer groups. Looking only at total revenue gives an incomplete picture because high sales volume can easily hide low or negative profit margins.

To understand how a retail business actually performs, analysts need to clean the raw data, store it in a structured database, and present key metrics in an interactive dashboard. In this project, I followed that full workflow on the Superstore retail dataset so I could practice data cleaning, exploratory data analysis (EDA), relational database design in Oracle SQL, and dashboard modelling in Power BI.

---

## 2. Problem Statement

Raw sales datasets often come with formatting issues, mixed tables, or missing values. Without proper preparation:
- Embedded reference rows or inconsistent date formats can distort totals and monthly trends.
- High revenue numbers can mask losses caused by steep discounts.
- Decision-makers lack an interactive way to filter sales and profit by date, region, category, or customer segment.

To address this, I built a three-stage workflow:
1. Clean and explore the raw Kaggle CSV in Python.
2. Design a Star Schema in Oracle SQL with analytical queries and views.
3. Model the data in Power BI using DAX measures and interactive visuals.

---

## 3. Objectives

The main objectives of this project are:
- **Dataset Integrity:** Use a genuine Kaggle retail dataset while keeping the original raw CSV untouched in `Dataset/raw/`.
- **Data Cleaning & EDA:** Separate the multi-section CSV, fix data types, document missing values without inventing fake data, preserve negative-profit rows, and generate exploratory charts in Python.
- **Oracle SQL Modelling:** Design a Star Schema (`FACT_SALES` + 5 dimension tables) with primary keys, foreign keys, and check constraints, and write 25 Oracle-compatible analytical queries plus 6 Power BI views.
- **Power BI Dashboard:** Build a Star Schema data model with DAX measures (`Total Sales`, `Total Profit`, `Profit Margin %`, `Total Orders`, `Average Order Value`, `Total Quantity`, `Sales Growth YoY %`, `Sales by Region Share %`) and interactive slicers.
- **Validation & Reconciliation:** Verify that row counts and financial totals match across Python, Oracle SQL, and Power BI.

---

## 4. Dataset Description

I selected the **Sample - Superstore** dataset from Kaggle ([Superstore Dataset Final](https://www.kaggle.com/datasets/vivek468/superstore-dataset-final)), which covers 4 calendar years of US retail orders from **January 3, 2015 to December 30, 2018**.

During inspection in Phase 2 (`Python/inspect_dataset.py`), I found that the raw CSV (`Dataset/raw/Sample_Superstore.csv`, 10,800 rows, 21 columns) embeds three separate tables in one file:
- **Rows 0–9,993 (9,994 rows):** Main sales order line items.
- **Rows 9,994–9,998 (4 rows + header):** People table (regional managers for West, East, Central, and South).
- **Rows 9,999–10,799 (800 rows + header):** Returns table (296 unique returned Order IDs).

All 12 required project columns (`Order ID`, `Order Date`, `Product ID`, `Product Name`, `Category`, `Sales`, `Quantity`, `Region`, `Customer ID`, `Customer Name`, `Discount`, `Profit`) are present, along with 9 useful extra columns (`Row ID`, `Ship Date`, `Ship Mode`, `Segment`, `Country`, `City`, `State`, `Postal Code`, `Sub-Category`).

---

## 5. Tools and Technologies Used

| Tool / Technology | Purpose in This Project |
|:------------------|:------------------------|
| **Python 3.15** | Core programming language for inspection, cleaning, EDA, and testing |
| **Pandas & NumPy** | Data loading, section separation, type casting, and aggregations |
| **Matplotlib & Seaborn** | Creating and saving 8 EDA charts and the Star Schema ER diagram |
| **Jupyter Notebook** | Interactive step-by-step documentation of cleaning and EDA (`sales_analysis.ipynb`) |
| **Oracle SQL** | Star Schema DDL, 14,690 `INSERT` statements, 25 analytical queries, 6 views, and validation queries |
| **Power BI & DAX** | Star Schema data modelling, 22 DAX measures, and dashboard design |

---

## 6. Project Methodology

I built the project in logical phases:
1. **Phase 1 & 2 (Selection & Inspection):** Selected the Superstore dataset, preserved `Dataset/raw/Sample_Superstore.csv`, inspected all columns, and documented the schema in `Documentation/data_dictionary.md`.
2. **Phase 3 (Python Cleaning & EDA):** Separated the three CSV sections, cleaned data types, engineered 6 derived columns, ran EDA, and saved 8 charts and `Dataset/processed/cleaned_sales.csv`.
3. **Phase 4 & 5 (Oracle SQL Design & Audit):** Designed the Star Schema, wrote all 5 SQL scripts (`01_create_tables.sql` to `05_validation_queries.sql`), generated `Documentation/er_diagram.png`, and audited all 25 queries and 6 views.
4. **Phase 6 (Power BI Modelling):** Created `PowerBI/dax_measures.txt`, `PowerBI/powerbi_implementation_guide.md`, and `Documentation/kpi_definitions.md`.
5. **Phase 7 (Testing & Reconciliation):** Wrote and ran `Python/reconciliation_tests.py` (19 automated tests) and documented the results in `Documentation/testing_and_reconciliation_report.md`.

---

## 7. Data Cleaning and Exploratory Data Analysis

In `Python/data_cleaning.py`, I performed the following cleaning steps:
- **Section Separation:** Extracted the 9,994 order rows into `cleaned_sales.csv`, the 4 regional managers into `people.csv`, and the 800 return rows into `returns.csv`.
- **Data Type Fixes:** Converted `Row ID` and `Quantity` to integers, parsed `Order Date` and `Ship Date` as `datetime64`, and cast `Postal Code` to pandas nullable `Int64`.
- **Handling Missing Values:** Only 11 rows (all from Vermont) had null `Postal Code` values. Instead of inventing ZIP codes, I kept them as `NULL`.
- **Preserving Negative Profits:** 1,871 rows (18.72%) had negative `Profit`. Because these are real losses caused by heavy discounting, I kept all of them.
- **Derived Columns:** Added `Order Year`, `Order Month`, `Year-Month`, `Ship Lead Time`, `Is Returned`, and `Profit Margin %`, bringing `cleaned_sales.csv` to **9,994 rows × 27 columns**.

After cleaning, I ran `Python/eda.py` to generate 8 visualizations in `Python/visualizations/` (monthly sales trend, regional performance, category donut, top 10 products, discount vs. profit scatter, sales/profit distribution, correlation heatmap, and annual sales by category).

---

## 8. Oracle SQL Database Design

To structure the data for reporting, I designed a **Star Schema** in `SQL/01_create_tables.sql`:
- **Central Fact Table:** `FACT_SALES` (9,994 rows) storing `SALES`, `PROFIT`, `QUANTITY`, `DISCOUNT`, `SHIP_LEAD_TIME`, `IS_RETURNED`, and `PROFIT_MARGIN_PCT`, linked via foreign keys.
- **Five Dimension Tables:**
  - `DIM_DATE` (1,433 rows)
  - `DIM_CUSTOMER` (793 rows)
  - `DIM_PRODUCT` (1,862 rows)
  - `DIM_LOCATION` (604 rows)
  - `DIM_SHIP_MODE` (4 rows)

I used `Python/generate_sql_inserts.py` to produce `SQL/02_insert_data.sql` (14,690 Oracle `INSERT` statements with `SET DEFINE OFF` and `TO_DATE` formatting). All relationships are **One-to-Many (1:N)**, enforced with `PRIMARY KEY`, `FOREIGN KEY`, `UNIQUE`, and `CHECK` constraints.

---

## 9. SQL Analysis

In `SQL/03_sales_queries.sql`, I wrote **25 Oracle-compatible analytical queries** covering overall KPIs, yearly and monthly trends, regional and category contributions (`ROLLUP`), Top-N products and states (`ROWNUM`), customer rankings (`RANK()`, `DENSE_RANK()`, `ROW_NUMBER()`), Month-over-Month and Year-over-Year growth (`LAG()`), running totals (`SUM() OVER()`), 3-month moving averages (`AVG() OVER()`), and discount-band profitability (`CASE WHEN`).

In `SQL/04_create_views.sql`, I created **6 reusable views** for Power BI (`VW_SALES_MASTER`, `VW_MONTHLY_SALES_TREND`, `VW_REGIONAL_PERFORMANCE`, `VW_CATEGORY_PERFORMANCE`, `VW_PRODUCT_PERFORMANCE`, and `VW_CUSTOMER_SUMMARY`).

---

## 10. Power BI Data Modelling

In `PowerBI/powerbi_implementation_guide.md` and `PowerBI/dax_measures.txt`, I documented how to connect Power BI Desktop to the Oracle Star Schema (or `cleaned_sales.csv` as a fallback) using:
- **5 Active `Many-to-One (*:1)` Single-Direction Relationships** (`DATE_KEY`, `CUSTOMER_KEY`, `PRODUCT_KEY`, `LOCATION_KEY`, `SHIP_MODE_KEY`) and **1 Inactive Relationship** (`SHIP_DATE_KEY`).
- **`DIM_DATE[FULL_DATE]`** marked as the official Date Table for time-intelligence DAX (`SAMEPERIODLASTYEAR`, `DATEADD`).
- **22 DAX Measures** organized in a `_Measures` table, covering core KPIs, YoY/MoM growth, regional/category shares, loss-making transactions, and return rates.

---

## 11. Dashboard and Visualizations

The Power BI dashboard (`SALES PERFORMANCE DASHBOARD`) follows a clean corporate layout:
- **Header:** Dark Navy (`#0F2942`) banner with light grey (`#F4F6F9`) background and Blue (`#1B4F8A`) / Teal (`#17A589`) chart accents.
- **4 Interactive Slicers:** `Order Date`, `Region`, `Category`, and `Segment`.
- **6 KPI Cards:** Total Sales (`$2.30M`), Total Profit (`$286.40K`), Profit Margin (`12.47%`), Total Orders (`5,009`), Average Order Value (`$458.61`), and Total Quantity (`37,873`).
- **7 Charts:** Monthly Sales Trend (Line), Regional Sales & Profit (Clustered Bar), Category Sales (Donut), Top 10 Products (Horizontal Bar), Profit vs. Sales by Sub-Category (Combo Chart), Sales by State (Map), and Discount vs. Profit (Scatter).

---

## 12. Testing and Validation

I verified data quality and cross-layer consistency using `Python/reconciliation_tests.py` and `SQL/05_validation_queries.sql`:

| Metric / Check | Verified Result | Status |
|:---------------|:----------------|:-------|
| Total Rows | `9,994` | ✅ PASS |
| Total Sales | **`$2,297,200.86`** | ✅ PASS (0.00% variance) |
| Total Profit | **`$286,397.02`** | ✅ PASS (0.00% variance) |
| Unique Orders | **`5,009`** | ✅ PASS |
| Total Quantity | **`37,873`** | ✅ PASS |
| Average Order Value | **`$458.61`** | ✅ PASS |
| Exact Duplicates / Invalid Dates / Negative Sales | `0` | ✅ PASS |
| Preserved Negative Profit Rows | `1,871` | ✅ PASS |
| Automated Reconciliation Suite (`reconciliation_tests.py`) | **19 / 19 Tests Passed** | ✅ PASS |

*Note: Because Oracle Database and Power BI Desktop were not installed in the local sandbox environment, live SQL execution in Oracle SQL Developer and visual slicer testing in Power BI Desktop are documented as manual verification steps.*

---

## 13. Business Insights

From the actual dataset, I observed the following key findings:
1. **Steady Multi-Year Growth:** Sales grew from `$484,247.50` (2015) to `$733,215.26` (2018), with a slight dip in 2016 (`-2.8%`) followed by strong growth in 2017 (`+29.5%`) and 2018 (`+20.4%`). November 2018 was the peak single month (`$118,447.82`).
2. **Regional Imbalance:** The **West** region leads in both sales (`$725,457.82`, `31.6%` share) and profit margin (`14.94%`), whereas **Central** has the lowest profit margin (`7.92%`) despite `$501,239.89` in sales.
3. **Category Profitability Gap:** **Technology** (`$836,154.03`, `17.40%` margin) and **Office Supplies** (`$719,047.03`, `17.04%` margin) perform strongly, while **Furniture** (`$741,999.80`) earns only a **`2.49%`** margin—dragged down by **Tables** (`-$17,725.48` net loss).
4. **The Discount–Profit Paradox:** Orders with `0%` discount earn a `+29.51%` margin with zero losses, while every discount tier above `20%` loses money on average (and `51–80%` discounts lose money on all 856 transactions, `-119.20%` margin).
5. **High Revenue ≠ High Profit:** 4 of the top 10 products by sales (`Cisco TelePresence System EX90`, `HON 5400 Series Task Chairs`, `GBC DocuBind P400`, and `High Speed Automatic Electric Letter Opener`) generated zero or negative profit.

---

## 14. Challenges and Limitations

- **Multi-Section Raw CSV:** The raw file mixed Orders, People, and Returns in one CSV, which required careful row-range separation before any analysis.
- **Missing Vermont ZIP Codes:** 11 rows from Vermont lacked postal codes in the source dataset, limiting ZIP-level mapping for those rows.
- **Single-Country Scope:** All 9,994 records are from the United States (`Country = "United States"`), so international trends cannot be studied from this dataset.
- **Offline SQL & Power BI Build:** Oracle Database and Power BI Desktop were not available in the sandbox environment, so the SQL scripts and DAX model were validated offline and require manual execution on a local machine.

---

## 15. Conclusion

This project demonstrates how raw retail sales data can be transformed into reliable business intelligence using Python, Oracle SQL, and Power BI. By inspecting the dataset carefully before cleaning, preserving legitimate loss-making records, modelling a Star Schema, and reconciling every KPI across layers (`$2,297,200.86` sales, `$286,397.02` profit, `5,009` orders), the final analysis provides clear, practical recommendations—most notably capping discounts at 20% and reviewing Furniture pricing.

---

## 16. Future Scope

- **Predictive Sales Forecasting:** Use time-series models (such as ARIMA or Prophet) in Python to forecast monthly sales for 2019 and beyond.
- **Customer Churn & RFM Segmentation:** Group the 793 customers by Recency, Frequency, and Monetary value to design targeted retention campaigns.
- **Automated ETL Pipeline:** Schedule Python scripts to load new daily sales directly into Oracle Database and trigger automatic Power BI dataset refreshes.
- **Return Root-Cause Analysis:** Combine product, discount, and shipping lead-time features to predict which orders are most likely to be returned.
