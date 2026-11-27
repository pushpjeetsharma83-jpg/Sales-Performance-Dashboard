# Power BI Implementation & Data Modelling Guide
**Dashboard Name:** `SALES PERFORMANCE ANALYTICS`  
**Theme:** Dark Navy Header (`#0F2942`), Light Grey Canvas (`#F4F6F9`), Blue (`#1B4F8A`) & Teal (`#17A589`) Accents, Red (`#C0392B`) for Losses.

---

## 1. Importing Data into Power BI Desktop

### Option A: Connect Directly to Oracle Database (Recommended)
1. Open **Power BI Desktop** → **Home** → **Get Data** → **More...** → **Database** → **Oracle database**.
2. Enter your Oracle Server/Service name (e.g., `localhost:1521/XEPDB1` or `localhost:1521/XE`).
3. Choose **Import** mode so all DAX time-intelligence functions work smoothly.
4. In the Navigator, select the **6 Star Schema tables**:
   - `FACT_SALES`
   - `DIM_DATE`
   - `DIM_CUSTOMER`
   - `DIM_PRODUCT`
   - `DIM_LOCATION`
   - `DIM_SHIP_MODE`
   *(If you want a quick single-table setup instead, you can import `VW_SALES_MASTER` from `04_create_views.sql`.)*
5. Click **Load**.

### Option B: Import from `cleaned_sales.csv` (If Oracle Client Drivers Aren't Installed)
If Oracle Data Access Components (ODAC) is not set up on your laptop:
1. Click **Get Data** → **Text/CSV** → choose `Dataset/processed/cleaned_sales.csv`.
2. In **Power Query Editor**, double-check the column data types (`Order Date` and `Ship Date` as Date, `Sales`/`Profit`/`Discount` as Decimal Number, `Quantity` as Whole Number) and click **Close & Apply**.

---

## 2. Star Schema Data Model & Relationships

Open **Model View** (left sidebar) and make sure these **5 active relationships** and **1 inactive relationship** are set up between `FACT_SALES` and the dimension tables:

| Relationship | From (Fact — Many) | To (Dimension — One) | Cardinality | Cross-Filter Direction | Active? |
|:-------------|:-------------------|:---------------------|:------------|:-----------------------|:--------|
| 1 | `FACT_SALES[DATE_KEY]` | `DIM_DATE[DATE_KEY]` | **Many-to-One (`*:1`)** | **Single** (`DIM_DATE` → `FACT_SALES`) | ✅ Yes |
| 2 | `FACT_SALES[SHIP_DATE_KEY]` | `DIM_DATE[DATE_KEY]` | **Many-to-One (`*:1`)** | **Single** | ❌ No (Inactive; use `USERELATIONSHIP` if needed) |
| 3 | `FACT_SALES[CUSTOMER_KEY]` | `DIM_CUSTOMER[CUSTOMER_KEY]` | **Many-to-One (`*:1`)** | **Single** (`DIM_CUSTOMER` → `FACT_SALES`) | ✅ Yes |
| 4 | `FACT_SALES[PRODUCT_KEY]` | `DIM_PRODUCT[PRODUCT_KEY]` | **Many-to-One (`*:1`)** | **Single** (`DIM_PRODUCT` → `FACT_SALES`) | ✅ Yes |
| 5 | `FACT_SALES[LOCATION_KEY]` | `DIM_LOCATION[LOCATION_KEY]` | **Many-to-One (`*:1`)** | **Single** (`DIM_LOCATION` → `FACT_SALES`) | ✅ Yes |
| 6 | `FACT_SALES[SHIP_MODE_KEY]` | `DIM_SHIP_MODE[SHIP_MODE_KEY]` | **Many-to-One (`*:1`)** | **Single** (`DIM_SHIP_MODE` → `FACT_SALES`) | ✅ Yes |

### Important Model Settings
1. **Mark as Date Table:** Select `DIM_DATE` → **Table tools** → **Mark as date table** → select `DIM_DATE[FULL_DATE]`.
2. **Geographic Data Categories:** In `DIM_LOCATION`, set Data Category for `COUNTRY` → *Country*, `STATE` → *State or Province*, `CITY` → *City*, `POSTAL_CODE` → *Postal Code*.
3. **Create `_Measures` Table:** Click **Home** → **Enter Data** → name it `_Measures` → **Load**. Paste all DAX measures from [dax_measures.txt](file:///C:/Users/sharm/.gemini/antigravity/scratch/Sales-Performance-Dashboard/PowerBI/dax_measures.txt) into `_Measures`.

---

## 3. Dashboard Layout & Visual Setup (16:9 Canvas)

### Section A: Header Banner (Top 0%–10%)
- Add a full-width rectangle shape: Fill `#0F2942` (Dark Navy).
- Title Textbox: **`SALES PERFORMANCE DASHBOARD`** (White, Bold, 22pt).
- Subtitle Textbox: **`Retail and E-commerce Business Intelligence (2015–2018)`** (Light Blue `#93C5FD`, 11pt).

### Section B: Interactive Slicers (Left or Top Filter Bar)
Add 4 slicers (use **Format → Edit Interactions** so every slicer filters all KPI cards and charts):
1. **Order Date** (`DIM_DATE[FULL_DATE]`) — Style: *Between* (date slider).
2. **Region** (`DIM_LOCATION[REGION]`) — Style: *Tile* or *Dropdown* (`West`, `East`, `Central`, `South`).
3. **Product Category** (`DIM_PRODUCT[CATEGORY]`) — Style: *Dropdown* (`Technology`, `Furniture`, `Office Supplies`).
4. **Customer Segment** (`DIM_CUSTOMER[SEGMENT]`) — Style: *Dropdown* (`Consumer`, `Corporate`, `Home Office`).

### Section C: KPI Cards Row (6 Cards)
| Card | Measure | Expected Unfiltered Value |
|:-----|:--------|:--------------------------|
| 1. Total Sales | `[Total Sales]` | **`$2.30M`** (`$2,297,200.86`) |
| 2. Total Profit | `[Total Profit]` | **`$286.40K`** (`$286,397.02`) |
| 3. Profit Margin | `[Profit Margin %]` | **`12.47%`** |
| 4. Total Orders | `[Total Orders]` | **`5,009`** |
| 5. Avg Order Value | `[Average Order Value]` | **`$458.61`** |
| 6. Total Quantity | `[Total Quantity]` | **`37,873`** |
*(Optional 7th card: `[Total Products]` = `1,862`)*

### Section D: Charts Grid (2 Rows × 3 Columns)
1. **Monthly Sales Trend (Line Chart):**
   - X-axis: `DIM_DATE[YEAR_MONTH]` (or Date hierarchy `Year` → `Month` for drill-down)
   - Y-axis: `[Total Sales]` | Tooltips: `[Total Profit]`, `[Sales Growth MoM %]`
2. **Regional Sales Performance (Clustered Bar Chart):**
   - Y-axis: `DIM_LOCATION[REGION]` | X-axis: `[Total Sales]`, `[Total Profit]`
3. **Category-wise Sales (Donut Chart):**
   - Legend: `DIM_PRODUCT[CATEGORY]` | Values: `[Total Sales]` | Tooltips: `[Profit Margin %]`, `[Category Sales Share %]`
4. **Top 10 Products (Horizontal Bar Chart):**
   - Y-axis: `DIM_PRODUCT[PRODUCT_NAME]` | X-axis: `[Total Sales]`
   - Visual Filter: `PRODUCT_NAME` → **Top N** → Top **10** by `[Total Sales]`
   - Conditional color: Teal `#17A589` if `[Total Profit] >= 0`, Red `#C0392B` if `[Total Profit] < 0`
5. **Profit vs Sales by Sub-Category (Line & Clustered Column Chart):**
   - X-axis: `DIM_PRODUCT[SUB_CATEGORY]` | Column Y-axis: `[Total Sales]` | Line Y-axis: `[Total Profit]`
6. **Sales by Region / State (Filled Map or Bubble Map):**
   - Location: `DIM_LOCATION[STATE]` | Bubble Size: `[Total Sales]` | Color Saturation: `[Profit Margin %]`
7. **Discount vs Profit Analysis (Scatter Chart — Page 2 or Bottom Row):**
   - X-axis: `FACT_SALES[DISCOUNT]` (Average) | Y-axis: `[Total Profit]` | Legend: `DIM_PRODUCT[CATEGORY]`

---

## 4. Reconciliation Checklist (Before Saving Screenshots)
With all slicers cleared, check that your Power BI KPI cards match Python & Oracle SQL:
- [ ] `[Total Sales]` = **`$2,297,200.86`**
- [ ] `[Total Profit]` = **`$286,397.02`**
- [ ] `[Total Orders]` = **`5,009`**
- [ ] `[Total Quantity]` = **`37,873`**
- [ ] `[Average Order Value]` = **`$458.61`**
- [ ] `[Profit Margin %]` = **`12.47%`**
- [ ] Save the file as `PowerBI/Sales_Performance_Dashboard.pbix` and save dashboard screenshots inside `Screenshots/`.
