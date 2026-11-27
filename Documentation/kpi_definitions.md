# KPI Definitions: Sales Performance Analytics

This document standardizes every Key Performance Indicator (KPI) used across **Python**, **Oracle SQL**, and **Power BI** so all three layers report identical numbers.

---

| # | KPI Name | Business Definition | Oracle SQL Formula | Power BI DAX Formula | Verified Benchmark |
|:-:|:---------|:--------------------|:-------------------|:---------------------|:-------------------|
| 1 | **Total Sales** | Gross retail revenue (USD) after discount across all line items | `ROUND(SUM(SALES), 2)` | `SUM(FACT_SALES[SALES])` | **`$2,297,200.86`** |
| 2 | **Total Profit** | Net profit (USD) including legitimate negative-profit transactions | `ROUND(SUM(PROFIT), 2)` | `SUM(FACT_SALES[PROFIT])` | **`$286,397.02`** |
| 3 | **Profit Margin %** | Net profit as a percentage of total revenue | `ROUND((SUM(PROFIT)/SUM(SALES))*100, 2)` | `DIVIDE([Total Profit], [Total Sales], 0)` | **`12.47%`** |
| 4 | **Total Orders** | Unique customer orders placed (distinct `ORDER_ID`s, not line items) | `COUNT(DISTINCT ORDER_ID)` | `DISTINCTCOUNT(FACT_SALES[ORDER_ID])` | **`5,009`** |
| 5 | **Average Order Value (AOV)** | Average revenue generated per unique order | `ROUND(SUM(SALES)/COUNT(DISTINCT ORDER_ID), 2)` | `DIVIDE([Total Sales], [Total Orders], 0)` | **`$458.61`** |
| 6 | **Total Quantity Sold** | Total physical units sold across all orders | `SUM(QUANTITY)` | `SUM(FACT_SALES[QUANTITY])` | **`37,873`** |
| 7 | **Total Products** | Distinct product SKUs sold | `COUNT(DISTINCT PRODUCT_KEY)` | `DISTINCTCOUNT(FACT_SALES[PRODUCT_KEY])` | **`1,862`** |
| 8 | **Total Customers** | Distinct customers who placed at least one order | `COUNT(DISTINCT CUSTOMER_KEY)` | `DISTINCTCOUNT(FACT_SALES[CUSTOMER_KEY])` | **`793`** |
| 9 | **YoY Sales Growth %** | Percentage change in sales compared to the prior year | `LAG()` over `YEAR` in `03_sales_queries.sql` | `DIVIDE([Total Sales] - [Previous Year Sales], [Previous Year Sales])` | `2017: +29.5%`, `2018: +20.4%` |
| 10 | **Regional Sales Share %** | Share of total revenue contributed by each region | `SUM(SALES) / SUM(SUM(SALES)) OVER () * 100` | `DIVIDE([Total Sales], [All Regions Sales], 0)` | West `31.6%`, East `29.5%`, Central `21.8%`, South `17.1%` |
| 11 | **Return Rate %** | Percentage of unique orders flagged in the Returns table | `COUNT(DISTINCT CASE WHEN IS_RETURNED=1 THEN ORDER_ID END) / COUNT(DISTINCT ORDER_ID)` | `DIVIDE([Returned Orders], [Total Orders], 0)` | **`5.91%`** (`296 / 5,009`) |
| 12 | **Loss-Making Transactions** | Line items where `PROFIT < 0` due to steep discounting | `SUM(CASE WHEN PROFIT < 0 THEN 1 ELSE 0 END)` | `CALCULATE(COUNTROWS(FACT_SALES), FACT_SALES[PROFIT] < 0)` | **`1,871`** (`18.72%`) |
