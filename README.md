# 🛒 E-commerce Sales Analytics: SQL · Python · Power BI

End-to-end analysis of **1M+ real transactions** from a UK-based online gift wholesaler (Dec 2009 – Dec 2011). I clean the data in Python, answer business questions in **SQL** (window functions, CTEs, RFM, cohorts) and present the results in a **Power BI** dashboard.

![SQL](https://img.shields.io/badge/SQL-SQLite-4479A1?style=flat-square)
![Python](https://img.shields.io/badge/Python-Pandas-3776AB?style=flat-square&logo=python&logoColor=white)
![Power BI](https://img.shields.io/badge/Power_BI-Dashboard-F2C811?style=flat-square&logo=powerbi&logoColor=black)

---

## 📌 At a Glance

| Revenue | Orders | Customers | Products | Countries |
|:---:|:---:|:---:|:---:|:---:|
| **£19.3M** | **39.4K** | **5,851** | **4,720** | **40+** |

## ❓ Business Questions

1. How is revenue trending, and is there seasonality?
2. Which products and markets drive revenue?
3. Which products are returned the most?
4. Who are the best customers, and who is about to churn? *(RFM segmentation)*
5. How many new customers come back to buy again? *(cohort retention)*
6. When do customers place orders?

---

## 💡 Key Insights

### 1. Sales are highly seasonal, and overall growth is flat
![Monthly revenue](images/monthly_revenue.png)

- **September–November generate ~41% of the year's revenue** (Jan–Nov 2011). November alone is **2.2× an average month**.
- Year-over-year, Jan–Nov revenue grew only **+2.1%** (£8.57M → £8.75M). The business repeats the same seasonal cycle without growing.

### 2. A small group of customers drives most of the revenue
![RFM segments](images/rfm_segments.png)

- **Champions are 26% of customers but bring in 72% of revenue.** The top 20% of customers account for **77%**.
- **443 "At Risk" customers** used to buy often and spend a lot, but haven't ordered recently. They represent **£1.35M** in historical revenue, which makes them the most valuable group to win back.
- About **1 in 3 customers are Hibernating or Lost**.

### 3. Most new customers don't come back
![Cohort retention](images/cohort_retention.png)

- On average only **~21% of new customers buy again in the following month**, and retention slides to **~15%** by months 8–10.
- Retention rises again around **month 12**, as customers return for the next holiday season.
- *The Dec 2009 cohort retains much better (35–50%) because it includes customers who were already buying before the dataset starts.*

### 4. The UK dominates, but a few international wholesalers are very valuable
![Top countries](images/top_countries.png)

- The **UK accounts for 85% of revenue**.
- **Netherlands** customers are worth **£25K each**, about **9.5× a UK customer** (£2.6K). Australia (£11.2K) and Denmark (£5.6K) are also well above average.
- EIRE's high figure comes from just **3 wholesale accounts**.

### 5. Revenue is spread across a long tail of products
![Top products](images/top_products.png)

- The best seller (*Regency Cakestand 3 Tier*) brings in only **1.7%** of revenue.
- **1,041 of 4,720 products (22%) generate 80% of revenue.**

### 6. Order timing
![Orders heatmap](images/orders_heatmap.png)

- Orders peak at **12:00–13:00**, and **Thursday** is the busiest day.
- There are **almost no Saturday orders** (30 in 2 years). Sunday trading is limited to 10:00–16:00.

### 7. Returns
- Returns total **£404K (2.1% of revenue)**, so the overall return rate is healthy.
- Some products stand out: **White Cherry Lights (35%)** and **Pantry Chopping Board (82%)**. These point to quality or description problems ([full list](reports/results/04_returns_analysis.csv)).

---

## ✅ Recommendations

| # | Recommendation | Based on |
|---|---|---|
| 1 | **Start the Q4 stock build and campaigns in August**, since revenue doubles from Sep to Nov | Insight 1 |
| 2 | **Run a win-back campaign for the 443 At-Risk customers** (£1.35M historical value) | Insight 2 |
| 3 | **Add a second-purchase offer within 30 days** of a customer's first order to lift the ~21% month-1 retention | Insight 3 |
| 4 | **Grow international B2B accounts** in high-value markets (Netherlands, Australia, Nordics) | Insight 4 |
| 5 | **Review the products with return rates above 30%** (quality, photos, descriptions) | Insight 7 |
| 6 | **Capture Customer ID on every order**. Today 13% of revenue can't be linked to a customer | Data quality |

---

## 📊 Power BI Dashboard

> 🚧 In progress. See the [build guide](powerbi/POWERBI_GUIDE.md) for the data model, DAX measures and page layout.

<!--
![Overview](images/dashboard_overview.png)
![RFM](images/dashboard_rfm.png)
![Timing & Returns](images/dashboard_timing_returns.png)
-->

---

## 🧹 Data Cleaning

The raw data has 1,067,371 rows. After cleaning, **1,002,358 sales rows** are left. Every rule and how many rows it removed is in the [cleaning log](reports/cleaning_log.md):

- Removed **34K duplicate rows** (the two source sheets overlap in December 2010)
- Moved **cancellations** (invoices starting with `C`) into a separate `returns` table
- Removed **non-product lines** (postage, bank charges, Amazon fees, manual adjustments, test codes)
- Removed lines with **zero or negative prices**
- Removed **order-entry errors**: orders cancelled in full within 1 hour. One example is an 80,995-unit order cancelled 12 minutes later. Left in, it would have made a minor product the #4 best seller
- Kept rows with **no Customer ID** for revenue totals, but excluded them from the customer analyses (RFM, cohorts)

## 🗂️ Project Structure

```
sales-analytics/
├── src/
│   ├── download_data.py      # 0. download the dataset from UCI
│   ├── clean.py              # 1. clean → CSVs + SQLite DB + cleaning log
│   └── run_analysis.py       # 2. run all SQL queries → results + charts
├── sql/
│   ├── 01_monthly_revenue.sql      # MoM / YoY growth with LAG()
│   ├── 02_top_products.sql         # RANK(), running share of revenue
│   ├── 03_country_performance.sql
│   ├── 04_returns_analysis.sql
│   ├── 05_rfm_segmentation.sql     # NTILE() scoring + segments
│   ├── 06_cohort_retention.sql     # cohort month index + retention %
│   └── 07_sales_by_day_hour.sql
├── reports/
│   ├── cleaning_log.md
│   └── results/              # CSV output of every query
├── powerbi/POWERBI_GUIDE.md
└── images/
```

## ▶️ How to Run

```bash
pip install -r requirements.txt
python src/download_data.py
python src/clean.py
python src/run_analysis.py
```

## 📚 Dataset

Chen, D. (2012). *Online Retail II* [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5CG6D. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

---

👤 **Ziad Mohamed**, Data Analyst · [LinkedIn](https://www.linkedin.com/in/ziad-mohamed-30401b239) · [GitHub](https://github.com/zozgaber)
