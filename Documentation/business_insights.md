# Business Insights: Sales Performance Dashboard
**Dataset:** Sample - Superstore (2015–2018) | **Analysis Date:** November 2026  
**Total Revenue:** $2,297,200.86 | **Profit Margin:** 12.47%

---

## 1. Overall KPI Summary

| KPI | Value | What It Tells Us |
|:----|:------|:-----------------|
| Total Sales | $2,297,200.86 | Total revenue across 4 years of US retail sales |
| Total Profit | $286,397.02 | 12.47% overall margin — shows that discounts are pulling profits down |
| Total Orders | 5,009 | Roughly 1,252 orders per year, growing steadily after 2016 |
| Total Customers | 793 | Fairly small customer base, so keeping repeat buyers matters a lot |
| Total Quantity | 37,873 units | High-volume, lower-priced items (Office Supplies) make up most units |
| Average Order Value | $458.61 | Higher-priced Technology items pull up the average order size |
| Return Rate | 296 orders (5.9%) | Nearly 6% of orders were returned |

---

## 2. Year-by-Year Sales Growth

| Year | Revenue | YoY Growth | Profit | Margin |
|:-----|:--------|:-----------|:-------|:-------|
| 2015 | $484,247.50 | — | $49,543.97 | 10.23% |
| 2016 | $470,532.51 | **–2.8%** | $61,618.60 | 13.10% |
| 2017 | $609,205.60 | **+29.5%** | $81,795.17 | 13.43% |
| 2018 | $733,215.26 | **+20.4%** | $93,439.27 | 12.74% |

> **Takeaway:** Sales dipped slightly in 2016 (–2.8%), though profit margins actually improved. From 2017 onward, revenue grew strongly, ending 51.4% higher in 2018 compared to 2015.

---

## 3. Regional Performance

| Region | Sales | Share | Profit | Margin | Observation |
|:-------|:------|:------|:-------|:-------|:------------|
| **West** | $725,457.82 | 31.6% | $108,418.45 | 14.94% | ⭐ Highest revenue and highest profit |
| **East** | $678,781.24 | 29.5% | $91,522.78 | 13.48% | Strong and consistent performer |
| **Central** | $501,239.89 | 21.8% | $39,706.36 | **7.92%** | ⚠️ Lowest margin — heavy discounting hurts profit |
| **South** | $391,721.91 | 17.1% | $46,749.43 | 11.93% | Lowest sales volume, moderate margin |

> **Recommendation:** Even though the Central region brings in over $500K in sales, its 7.92% margin is roughly half of the West region's margin. Management should review discount approvals in the Central region.

---

## 4. Category Performance

| Category | Sales | Share | Profit | Margin | Recommendation |
|:---------|:------|:------|:-------|:-------|:---------------|
| **Technology** | $836,154.03 | 36.4% | $145,454.95 | **17.4%** | ⭐ Best category — focus growth efforts here |
| **Office Supplies** | $719,047.03 | 31.3% | $122,490.80 | **17.0%** | High volume and healthy margin |
| **Furniture** | $741,999.80 | 32.3% | $18,451.27 | **2.5%** | ⚠️ Very weak margin — needs pricing review |

> **Recommendation:** Furniture makes up 32.3% of total sales ($742K) but generates only 2.5% profit ($18.4K). Inside Furniture, the **Tables** sub-category actually loses money overall (**–8.6% margin**). The company should reconsider heavy discounts on Furniture items.

---

## 5. The Discount–Profit Paradox (Key Finding)

One of the clearest patterns I found in this dataset is how discounts affect profit:

| Discount Band | Records | Avg Profit | Loss-Rows | Margin |
|:-------------|:--------|:-----------|:----------|:-------|
| **0% (no discount)** | 4,798 | +$66.90 | 0 | **+29.5%** |
| 1–10% | 94 | +$96.06 | 4 | +16.6% |
| 11–20% | 3,709 | +$24.74 | 519 | +11.6% |
| **21–30%** | 227 | **–$45.68** | 208 | **–10.1%** |
| **31–40%** | 233 | **–$109.22** | 207 | **–19.4%** |
| **41–50%** | 77 | **–$298.70** | 77 | **–35.7%** |
| **51–80%** | 856 | **–$89.44** | 856 | **–119.2%** |

> **What this means:** Orders with 0% discount earn a +29.5% margin and zero losses. Once the discount crosses 20%, average profit turns negative. At 51–80% discount, every single one of the 856 transactions loses money.
>
> **Recommendation:** Cap standard discounts at 20% and require manager approval for anything higher.

---

## 6. Top 10 Products by Sales

| Rank | Product | Sales | Profit | Margin |
|:-----|:--------|:------|:-------|:-------|
| 1 | Canon imageCLASS 2200 Advanced Copier | $61,599.82 | $25,199.93 | +40.9% |
| 2 | Fellowes PB500 Electric Punch Plastic Comb Binding | $27,453.07 | $6,468.26 | +23.6% |
| 3 | Cisco TelePresence System EX90 Videoconferencing | $22,638.48 | $-1,811.08 | –8.0% |
| 4 | HON 5400 Series Task Chairs | $21,870.58 | $0.00 | 0.0% |
| 5 | GBC DocuBind TL300 Electric Binding System | $19,823.48 | $2,233.51 | +11.3% |
| 6 | GBC Ibimaster 500 Manual ProClick Binding System | $19,024.50 | $760.98 | +4.0% |
| 7 | Hewlett Packard LaserJet 3310 Copier | $18,839.69 | $6,983.88 | +37.1% |
| 8 | HP Designjet T520 Inkjet Large Format Printer | $18,374.90 | $4,094.98 | +22.3% |
| 9 | GBC DocuBind P400 Electric Binding System | $17,965.07 | –$1,878.17 | –10.5% |
| 10 | High Speed Automatic Electric Letter Opener | $17,030.31 | –$262.00 | –1.5% |

> **Takeaway:** High sales do not always mean high profit—4 of the top 10 revenue-generating products actually made zero or negative profit because of discounts.

---

## 7. Practical Business Recommendations

1. **Cap discounts at 20%** — Every discount tier above 20% loses money on average.
2. **Prioritize Technology products** — Technology delivers both the highest revenue share (36.4%) and the highest profit margin (17.4%).
3. **Fix Furniture pricing, especially Tables** — Tables run at a –8.6% margin and pull the whole Furniture category down to 2.5%.
4. **Replicate West & East practices in Central** — West (14.94%) and East (13.48%) generate 61.1% of revenue with healthy margins, while Central lags at 7.92%.
5. **Review the 296 returned orders** — Check which products and discount levels are driving returns.
6. **Plan inventory for Q4 peaks** — November is consistently the highest-selling month (peaking at $118,447.82 in November 2018).
7. **Focus on repeat customers** — With 793 unique customers over 4 years, loyalty programs can increase repeat order volume.
