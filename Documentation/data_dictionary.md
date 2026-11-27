# Data Dictionary: Superstore Sales Dataset

## Dataset Source
- **Name:** Sample - Superstore (Kaggle)
- **Primary URL:** [https://www.kaggle.com/datasets/vivek468/superstore-dataset-final](https://www.kaggle.com/datasets/vivek468/superstore-dataset-final)
- **Mirror URLs:**
  - [https://www.kaggle.com/datasets/kyanyoga/sample-superstore](https://www.kaggle.com/datasets/kyanyoga/sample-superstore)
  - [https://www.kaggle.com/datasets/jr2ngb/superstore-data](https://www.kaggle.com/datasets/jr2ngb/superstore-data)
- **GitHub Mirror (download source):** [leonism/sample-superstore](https://github.com/leonism/sample-superstore)
- **Domain:** Retail & E-commerce (US Market)
- **Country Coverage:** United States
- **Time Period:** January 3, 2015 – December 30, 2018 (4 calendar years)

---

## File Structure

The raw CSV (`Sample_Superstore.csv`) contains **three embedded data sections** in a single file:

| Section | Row Range (0-indexed) | Record Count | Description |
|:--------|:---------------------|:-------------|:------------|
| **Orders (Main)** | Rows 0 – 9,993 | **9,994 records** | Complete sales transactions with 21 columns |
| **People** | Rows 9,994 – 9,998 | 4 records + header | Regional manager to Region mapping |
| **Returns** | Rows 9,999 – 10,799 | 800 records + header | Returned Order IDs (Returned = "Yes") |

> [!IMPORTANT]
> Only the first **9,994 rows** represent genuine transactional data. The People and Returns sections are supplementary reference tables embedded at the end of the same CSV. During data cleaning (Phase 3), these will be extracted into separate dataframes.

---

## Column Definitions (Orders Table — 21 Columns)

### Identifier Columns

| # | Column Name | Data Type (pandas) | Business Description | Nullable | Unique Values | Sample |
|:-:|:------------|:-------------------|:---------------------|:---------|:--------------|:-------|
| 1 | **Row ID** | object (string/int) | Sequential row identifier within the dataset. Unique per row. | No | 9,994 | `1`, `2`, `3` |
| 2 | **Order ID** | object (string) | Unique identifier for each customer order. Format: `XX-YYYY-NNNNNN`. Multiple rows can share the same Order ID (multi-item orders). | No | 5,009 | `CA-2017-152156`, `US-2016-108966` |

### Date Columns

| # | Column Name | Data Type (pandas) | Business Description | Nullable | Unique Values | Date Range | Sample |
|:-:|:------------|:-------------------|:---------------------|:---------|:--------------|:-----------|:-------|
| 3 | **Order Date** | object (string) | Date when the customer placed the order. Format: `M/D/YYYY`. | No | 1,236 | Jan 3, 2015 – Dec 30, 2018 | `11/8/2017`, `6/12/2017` |
| 4 | **Ship Date** | object (string) | Date when the order was shipped to the customer. Format: `M/D/YYYY`. Always ≥ Order Date. | No | 1,334 | Jan 7, 2015 – Jan 5, 2019 | `11/11/2017`, `6/16/2017` |

### Shipping Column

| # | Column Name | Data Type (pandas) | Business Description | Nullable | Unique Values | Categories | Distribution |
|:-:|:------------|:-------------------|:---------------------|:---------|:--------------|:-----------|:-------------|
| 5 | **Ship Mode** | object (string) | Shipping method selected for the order. | No | 4 | Standard Class (59.7%), Second Class (19.5%), First Class (15.4%), Same Day (5.4%) | Standard Class dominates |

### Customer Columns

| # | Column Name | Data Type (pandas) | Business Description | Nullable | Unique Values | Sample |
|:-:|:------------|:-------------------|:---------------------|:---------|:--------------|:-------|
| 6 | **Customer ID** | object (string) | Unique identifier for each customer. Format: `XX-NNNNN`. | No | 793 | `CG-12520`, `DV-13045` |
| 7 | **Customer Name** | object (string) | Full name of the customer. | No | 793 | `Claire Gute`, `Sean O'Donnell` |
| 8 | **Segment** | object (string) | Business segment the customer belongs to. | No | 3 | Consumer (51.9%), Corporate (30.1%), Home Office (18.0%) |

### Geographic Columns

| # | Column Name | Data Type (pandas) | Business Description | Nullable | Unique Values | Sample |
|:-:|:------------|:-------------------|:---------------------|:---------|:--------------|:-------|
| 9 | **Country** | object (string) | Country of the customer's delivery address. All values = "United States". | No | 1 | `United States` |
| 10 | **City** | object (string) | City of delivery. | No | 531 | `Henderson`, `Los Angeles`, `Fort Lauderdale` |
| 11 | **State** | object (string) | US state of delivery. | No | 49 | `Kentucky`, `California`, `Florida` |
| 12 | **Postal Code** | float64 | 5-digit US ZIP code. Stored as float because Vermont (11 rows) has null values. | **Yes (11 nulls — Vermont only)** | 630 | `42420.0`, `90036.0` |
| 13 | **Region** | object (string) | US geographic sales region. | No | 4 | West (32.0%), East (28.5%), Central (21.3%), South (16.3%) |

### Product Columns

| # | Column Name | Data Type (pandas) | Business Description | Nullable | Unique Values | Sample |
|:-:|:------------|:-------------------|:---------------------|:---------|:--------------|:-------|
| 14 | **Product ID** | object (string) | Unique product identifier. Format: `CAT-SC-NNNNNNNN`. | No | 1,862 | `FUR-BO-10001798`, `OFF-LA-10000240` |
| 15 | **Category** | object (string) | High-level product category. | No | 3 | Office Supplies (60.3%), Furniture (21.2%), Technology (18.5%) |
| 16 | **Sub-Category** | object (string) | Granular product sub-category within each Category. | No | 17 | Binders (15.2%), Paper (13.7%), Furnishings (9.6%), Phones (8.9%), ... |
| 17 | **Product Name** | object (string) | Full descriptive name of the product. | No | 1,850 | `Bush Somerset Collection Bookcase` |

### Financial Columns

| # | Column Name | Data Type (pandas) | Business Description | Nullable | Unique Values | Min | Max | Mean | Sample |
|:-:|:------------|:-------------------|:---------------------|:---------|:--------------|:----|:----|:-----|:-------|
| 18 | **Sales** | float64 | Total revenue (USD) for the line item (Unit Price × Quantity, after discount). | No | 5,825 | \$0.44 | \$22,638.48 | \$229.86 | `261.96`, `14.62` |
| 19 | **Quantity** | float64 (integer values) | Number of units ordered in the line item. | No | 14 | 1 | 14 | 3.79 | `2`, `5`, `3` |
| 20 | **Discount** | float64 | Discount percentage applied to the line item (0.0 = no discount, 0.8 = 80% off). | No | 12 | 0.00 | 0.80 | 0.16 | `0.0`, `0.45`, `0.2` |
| 21 | **Profit** | float64 | Net profit (USD) earned on the line item. **Can be negative** (losses from deep discounts or returns). | No | 7,287 | -\$6,599.98 | \$8,399.98 | \$28.66 | `41.91`, `-383.03` |

---

## Supplementary Tables (Embedded in Same CSV)

### People Table (4 records)

| Person | Region |
|:-------|:-------|
| Anna Andreadi | West |
| Chuck Magee | East |
| Kelly Williams | Central |
| Cassandra Brandow | South |

> Regional managers responsible for each sales region.

### Returns Table (800 records, 296 unique Order IDs)

| Returned | Order ID |
|:---------|:---------|
| Yes | CA-2015-100762 |
| Yes | CA-2015-100867 |
| ... | ... |

> Tracks which orders were returned. Some orders have multiple returned line items.

---

## Key Data Quality Observations

| # | Finding | Severity | Detail |
|:-:|:--------|:---------|:-------|
| 1 | **Multi-section CSV** | ⚠️ Medium | The raw CSV embeds 3 tables (Orders, People, Returns) end-to-end. Only the first 9,994 rows are order transactions. |
| 2 | **Vermont Postal Codes missing** | ⚠️ Low | 11 rows from Vermont have null Postal Code. This is a known issue in the Superstore dataset. Burlington, VT ZIP = 05401. |
| 3 | **Postal Code as float** | ⚠️ Low | Due to null values, pandas reads Postal Code as float64 instead of integer. Will be corrected in cleaning. |
| 4 | **Negative Profit values** | ✅ Expected | 1,871 rows (18.7%) have negative profit. These represent legitimate business losses from heavy discounts (up to 80%) on categories like Tables and Binders. **Do NOT delete these.** |
| 5 | **No negative Sales values** | ✅ Clean | All 9,994 Sales values are positive (min = \$0.44). |
| 6 | **No negative Quantity values** | ✅ Clean | All quantities are ≥ 1. |
| 7 | **Zero Discount rows** | ✅ Expected | 4,798 rows (48.0%) have Discount = 0.0 (no discount applied). Normal for retail data. |
| 8 | **Zero Profit rows** | ✅ Expected | 65 rows have exactly zero profit (break-even transactions). |
| 9 | **Date parsing** | ✅ Clean | All 9,994 Order Date and Ship Date values parse successfully with no invalid/unparseable dates. |
| 10 | **Country is constant** | ℹ️ Info | All rows have Country = "United States". This column has no analytical variance. |
| 11 | **No exact duplicate orders** | ✅ Clean | Among the 9,994 valid transaction rows, there are no exact duplicate rows. The 504 "duplicates" reported by the initial scan were all from the stub/Returns section. |

---

## Aggregate Totals (Verification Benchmarks)

These totals are computed from the **9,994 valid order rows** and will serve as reconciliation benchmarks across Python, Oracle SQL, and Power BI:

| KPI | Value |
|:----|:------|
| **Total Sales (Revenue)** | \$2,297,200.86 |
| **Total Profit** | \$286,397.02 |
| **Total Orders (Unique Order IDs)** | 5,009 |
| **Total Line Items (Rows)** | 9,994 |
| **Total Quantity Sold** | 37,873 |
| **Average Order Value** | \$458.61 (Total Sales ÷ Unique Orders) |
| **Average Profit per Order** | \$57.18 |
| **Unique Customers** | 793 |
| **Unique Products** | 1,862 |
| **Profit Margin %** | 12.47% |
| **Date Range** | Jan 3, 2015 – Dec 30, 2018 |
| **Returned Orders** | 296 unique Order IDs (800 line items) |
