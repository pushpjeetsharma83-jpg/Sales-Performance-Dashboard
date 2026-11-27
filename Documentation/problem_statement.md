# Problem Statement: Sales Performance Analytics and Interactive Dashboard

## 1. Academic Context
- **Institution:** ABES Engineering College
- **Course:** B.Tech (2nd Year)
- **Domain:** Retail and E-commerce Data Analytics
- **Main Goal:** Build a complete data analytics project from scratch using real retail data—starting from data cleaning in Python, moving to an Oracle SQL database, and finishing with an interactive Power BI dashboard.

---

## 2. Business Background
Retail companies handle thousands of orders every day across different regions, product categories, and customer groups. When management only looks at total revenue, it is easy to miss where money is actually being lost. To make better decisions, a retail business needs clear answers to a few practical questions:
1. **Sales vs. Profit:** Which products and customer segments bring in real profit, and where are heavy discounts eating into margins?
2. **Regional Performance:** Which regions and states perform well, and which ones have low margins?
3. **Time Trends:** How do sales change month by month and year by year, and when do seasonal peaks happen?
4. **Customer Behavior:** How do order frequency and order values differ across Consumer, Corporate, and Home Office customers?

---

## 3. The Core Problem
Raw sales CSV files often contain formatting issues, mixed tables, or missing fields. If this data is analysed without proper cleaning and structure:
- Unparsed dates or mixed reference rows can skew totals and trends.
- High sales numbers can hide losses caused by aggressive discounting.
- Managers do not have an interactive way to filter results by date, region, or category and see the impact immediately.

---

## 4. Proposed Solution
In this project, I built a three-stage analytics workflow to solve these problems:
1. **Python (Pandas, NumPy, Matplotlib, Seaborn):** Clean and validate the raw Kaggle dataset, separate embedded reference tables, examine negative-profit orders, and generate exploratory charts.
2. **Oracle SQL:** Organize the cleaned data into a Star Schema (`FACT_SALES` and five dimension tables) with primary and foreign keys, write 25 analytical queries, and create reusable views.
3. **Power BI:** Connect to the Star Schema, write DAX measures for key KPIs (Total Sales, Total Profit, Profit Margin, Total Orders, Average Order Value, Total Quantity), and build an interactive dashboard with slicers and drill-downs.
