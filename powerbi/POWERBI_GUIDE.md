# Power BI Dashboard: Build Guide

The dashboard is built in **Power BI Desktop** on top of the cleaned files produced by `src/clean.py` and `src/run_analysis.py`.

## 1. Load the data

*Home → Get data → Text/CSV*, then load these files from `data/processed/`:

| File | Table name | Grain |
|---|---|---|
| `sales.csv` | `Sales` | one row per invoice line |
| `returns.csv` | `Returns` | one row per cancelled line |
| `rfm_segments.csv` | `RFM` | one row per customer |

In Power Query, check the column types:
- `invoice_date` → **Date/Time**
- `customer_id` → **Whole number**
- `revenue`, `unit_price` → **Decimal number**

## 2. Date table

*Modeling → New table*:

```DAX
Calendar =
ADDCOLUMNS (
    CALENDAR ( DATE ( 2009, 12, 1 ), DATE ( 2011, 12, 31 ) ),
    "Year", YEAR ( [Date] ),
    "Month", FORMAT ( [Date], "MMM" ),
    "MonthNo", MONTH ( [Date] ),
    "YearMonth", FORMAT ( [Date], "YYYY-MM" ),
    "Weekday", FORMAT ( [Date], "ddd" ),
    "WeekdayNo", WEEKDAY ( [Date], 2 )
)
```

Mark it as a date table (*Table tools → Mark as date table → Date*). Sort `Month` by `MonthNo` and `Weekday` by `WeekdayNo`.

In `Sales` and `Returns` add a date-only column so they can join to the calendar. Use the same formula in `Returns`, replacing `Sales` with `Returns`:

```DAX
Date = DATE ( YEAR ( Sales[invoice_date] ), MONTH ( Sales[invoice_date] ), DAY ( Sales[invoice_date] ) )
```

## 3. Relationships (Model view)

- `Calendar[Date]` 1 → * `Sales[Date]`
- `Calendar[Date]` 1 → * `Returns[Date]`
- `RFM[customer_id]` 1 → * `Sales[customer_id]`

## 4. Measures

Create an empty table called `_Measures` (*Enter data*, then OK) and add:

```DAX
Revenue = SUM ( Sales[revenue] )

Orders = DISTINCTCOUNT ( Sales[invoice] )

Customers = DISTINCTCOUNT ( Sales[customer_id] )

Avg Order Value = DIVIDE ( [Revenue], [Orders] )

Units Sold = SUM ( Sales[quantity] )

Returned Revenue = SUM ( Returns[revenue] )

Return Rate % = DIVIDE ( [Returned Revenue], [Revenue] )

Revenue PY = CALCULATE ( [Revenue], SAMEPERIODLASTYEAR ( 'Calendar'[Date] ) )

Revenue YoY % = DIVIDE ( [Revenue] - [Revenue PY], [Revenue PY] )

Revenue MoM % =
VAR prev = CALCULATE ( [Revenue], DATEADD ( 'Calendar'[Date], -1, MONTH ) )
RETURN DIVIDE ( [Revenue] - prev, prev )

Revenue Share % =
DIVIDE ( [Revenue], CALCULATE ( [Revenue], ALL ( Sales ) ) )
```

Format `Revenue`, `Avg Order Value` and `Returned Revenue` as currency **£**, and the `%` measures as percentages.

## 5. Report pages

Use one theme across pages (*View → Themes*). Use blue as the main colour, grey for comparisons and red only for alerts.

### Page 1: Sales Overview
- **KPI cards:** Revenue · Orders · Customers · Avg Order Value · Return Rate %
- **Line/column chart:** Revenue by `Calendar[YearMonth]`
- **Bar chart:** Top 10 products by Revenue (*Filters → Top N = 10 by Revenue*)
- **Map or bar chart:** Revenue by country
- **Slicers:** Year, Country

### Page 2: Customer Segments (RFM)
- **Donut or bar chart:** count of `RFM[customer_id]` by `segment`
- **Clustered bar chart:** Revenue by `segment`
- **Table:** customer_id, segment, recency_days, frequency, monetary (sorted by monetary)
- **Slicer:** segment

### Page 3: Timing & Returns
- **Matrix heatmap:** rows `Calendar[Weekday]`, columns hour, values Orders, with conditional formatting set to background colour. Add an `Hour = HOUR ( Sales[invoice_date] )` column first.
- **Bar chart:** Top 10 products by Returned Revenue
- **Line chart:** Return Rate % by month

## 6. Publish to the repo

1. Save the report as `powerbi/sales_dashboard.pbix`.
2. Take a screenshot of each page and save them to `images/` as:
   - `dashboard_overview.png`
   - `dashboard_rfm.png`
   - `dashboard_timing_returns.png`
3. Uncomment the dashboard section in the main `README.md`.
