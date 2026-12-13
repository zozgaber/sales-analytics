"""
Step 2: Run every query in sql/ against data/sales.db, save the results and draw the charts.

Outputs
-------
reports/results/<query>.csv   result of each SQL file
images/*.png                  charts used in the README
data/processed/rfm_segments.csv   customer-level RFM table (for Power BI)
"""
from pathlib import Path
import sqlite3

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "sales.db"
SQL_DIR = ROOT / "sql"
RESULTS = ROOT / "reports" / "results"
IMAGES = ROOT / "images"

BLUE, GREY, RED = "#2563EB", "#9CA3AF", "#DC2626"
plt.rcParams.update({
    "figure.dpi": 120, "axes.spines.top": False, "axes.spines.right": False,
    "axes.titleweight": "bold", "axes.titlesize": 13, "font.size": 10,
})
gbp = mtick.FuncFormatter(lambda x, _: f"£{x/1e6:.1f}M" if x >= 1e6 else f"£{x/1e3:.0f}K")


def run_queries() -> dict[str, pd.DataFrame]:
    RESULTS.mkdir(parents=True, exist_ok=True)
    out = {}
    with sqlite3.connect(DB) as con:
        for f in sorted(SQL_DIR.glob("*.sql")):
            df = pd.read_sql_query(f.read_text(encoding="utf-8"), con)
            df.to_csv(RESULTS / f"{f.stem}.csv", index=False)
            out[f.stem] = df
            print(f"{f.name:<32} {len(df):>6} rows")
    return out


def save(fig, name):
    fig.tight_layout()
    fig.savefig(IMAGES / name, bbox_inches="tight")
    plt.close(fig)


def chart_monthly(df):
    df = df[df["is_partial_month"] == 0]
    fig, ax = plt.subplots(figsize=(11, 4.2))
    colors = [RED if m.endswith("-11") else BLUE for m in df["month"]]
    ax.bar(df["month"], df["revenue"], color=colors)
    ax.yaxis.set_major_formatter(gbp)
    ax.set_title("Monthly revenue: November is the peak every year (red)")
    ax.tick_params(axis="x", rotation=60)
    save(fig, "monthly_revenue.png")


def chart_products(df):
    df = df.head(10).iloc[::-1]
    fig, ax = plt.subplots(figsize=(9, 4.8))
    labels = df["description"].str.title().str.slice(0, 38)
    ax.barh(labels, df["revenue"], color=BLUE)
    ax.xaxis.set_major_formatter(gbp)
    ax.set_title("Top 10 products by revenue")
    save(fig, "top_products.png")


def chart_countries(df):
    uk_share = df.loc[df["country"] == "United Kingdom", "revenue_share_pct"].iloc[0]
    top = df[df["country"] != "United Kingdom"].head(10).iloc[::-1]
    fig, ax = plt.subplots(figsize=(9, 4.8))
    ax.barh(top["country"], top["revenue"], color=BLUE)
    for y, (rev, rpc) in enumerate(zip(top["revenue"], top["revenue_per_customer"])):
        ax.text(rev, y, f"  £{rpc/1e3:,.1f}K per customer", va="center", fontsize=8, color="#374151")
    ax.xaxis.set_major_formatter(gbp)
    ax.set_xlim(0, top["revenue"].max() * 1.45)
    ax.set_title(f"Top 10 markets outside the UK (UK = {uk_share:.0f}% of revenue)")
    save(fig, "top_countries.png")


def chart_rfm(df):
    order = ["Champions", "Loyal", "New / Promising", "Needs Attention", "At Risk", "Hibernating", "Lost"]
    seg = (df.groupby("segment")
             .agg(customers=("customer_id", "count"), revenue=("monetary", "sum"))
             .reindex(order))
    seg["customers_pct"] = 100 * seg["customers"] / seg["customers"].sum()
    seg["revenue_pct"] = 100 * seg["revenue"] / seg["revenue"].sum()

    fig, ax = plt.subplots(figsize=(10, 4.5))
    x = range(len(seg))
    ax.bar([i - 0.2 for i in x], seg["customers_pct"], width=0.4, color=GREY, label="% of customers")
    ax.bar([i + 0.2 for i in x], seg["revenue_pct"], width=0.4, color=BLUE, label="% of revenue")
    ax.set_xticks(list(x), seg.index, rotation=15)
    ax.yaxis.set_major_formatter(mtick.PercentFormatter())
    ax.set_title("RFM segments: share of customers vs share of revenue")
    ax.legend(frameon=False)
    save(fig, "rfm_segments.png")
    return seg


def chart_cohorts(df):
    pivot = df.pivot(index="cohort_month", columns="month_index", values="retention_pct")
    pivot = pivot.loc[:, 0:12].head(13)
    fig, ax = plt.subplots(figsize=(11, 6))
    im = ax.imshow(pivot.values, cmap="Blues", vmin=0, vmax=50, aspect="auto")
    ax.set_xticks(range(pivot.shape[1]), pivot.columns)
    ax.set_yticks(range(pivot.shape[0]), pivot.index)
    ax.set_xlabel("Months since first purchase")
    ax.set_ylabel("Cohort (first purchase month)")
    for i in range(pivot.shape[0]):
        for j in range(pivot.shape[1]):
            v = pivot.values[i, j]
            if pd.notna(v) and j > 0:
                ax.text(j, i, f"{v:.0f}", ha="center", va="center", fontsize=8,
                        color="white" if v > 30 else "black")
    ax.set_title("Customer retention by cohort (%), first 13 cohorts")
    fig.colorbar(im, ax=ax, format=mtick.PercentFormatter(), shrink=0.8)
    save(fig, "cohort_retention.png")


def chart_heatmap(df):
    pivot = df.pivot(index="weekday", columns="hour", values="orders").fillna(0)
    fig, ax = plt.subplots(figsize=(11, 3.6))
    im = ax.imshow(pivot.values, cmap="Blues", aspect="auto")
    ax.set_xticks(range(pivot.shape[1]), pivot.columns)
    ax.set_yticks(range(pivot.shape[0]), [w[2:] for w in pivot.index])
    ax.set_xlabel("Hour of day")
    ax.set_title("Orders by weekday and hour")
    fig.colorbar(im, ax=ax, shrink=0.8)
    save(fig, "orders_heatmap.png")


if __name__ == "__main__":
    IMAGES.mkdir(exist_ok=True)
    r = run_queries()
    chart_monthly(r["01_monthly_revenue"])
    chart_products(r["02_top_products"])
    chart_countries(r["03_country_performance"])
    seg = chart_rfm(r["05_rfm_segmentation"])
    chart_cohorts(r["06_cohort_retention"])
    chart_heatmap(r["07_sales_by_day_hour"])
    r["05_rfm_segmentation"].to_csv(ROOT / "data" / "processed" / "rfm_segments.csv", index=False)
    seg.round(1).to_csv(RESULTS / "rfm_segment_summary.csv")
    print("\nRFM summary\n", seg.round(1))
