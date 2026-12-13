"""
Step 1: Load the raw Online Retail II workbook, clean it and save analysis-ready tables.

Outputs
-------
data/processed/sales.csv    valid sales lines (one row per invoice line)
data/processed/returns.csv  cancelled / returned lines
data/sales.db               SQLite database with the same two tables (used by sql/*.sql)
reports/cleaning_log.md     every cleaning rule and how many rows it removed
"""
from pathlib import Path
import sqlite3

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "online_retail_II.xlsx"
PROCESSED = ROOT / "data" / "processed"
DB = ROOT / "data" / "sales.db"
LOG = ROOT / "reports" / "cleaning_log.md"

# Stock codes that are not real products (postage, fees, manual adjustments, tests, vouchers)
NON_PRODUCT_CODES = {
    "POST", "DOT", "M", "C2", "D", "S", "B", "BANK CHARGES", "ADJUST",
    "AMAZONFEE", "CRUK", "PADS",
}


def load_raw() -> pd.DataFrame:
    sheets = pd.read_excel(RAW, sheet_name=None, dtype={"Invoice": str, "StockCode": str})
    df = pd.concat(sheets.values(), ignore_index=True)
    df = df.rename(columns={
        "Invoice": "invoice", "StockCode": "stock_code", "Description": "description",
        "Quantity": "quantity", "InvoiceDate": "invoice_date", "Price": "unit_price",
        "Customer ID": "customer_id", "Country": "country",
    })
    df["stock_code"] = df["stock_code"].str.strip().str.upper()
    df["description"] = df["description"].str.strip()
    return df


def is_non_product(code: pd.Series) -> pd.Series:
    return (
        code.isin(NON_PRODUCT_CODES)
        | code.str.startswith("TEST")
        | code.str.startswith("GIFT_")
    )


def entry_errors(sales: pd.DataFrame, returns: pd.DataFrame) -> tuple[pd.Index, pd.Index]:
    """Sales lines that were cancelled in full (same customer, product, quantity and price)
    within one hour. These are typing mistakes, e.g. an 80,995-unit order cancelled 12 minutes later,
    and would otherwise distort the product rankings."""
    keys = ["customer_id", "stock_code", "unit_price"]
    s = sales.dropna(subset=["customer_id"]).reset_index(names="sale_idx")
    r = returns.dropna(subset=["customer_id"]).reset_index(names="return_idx")
    r = r.assign(quantity=r["quantity"].abs())
    m = s.merge(r, on=keys + ["quantity"], suffixes=("", "_ret"))
    delta = m["invoice_date_ret"] - m["invoice_date"]
    m = m[(delta >= pd.Timedelta(0)) & (delta <= pd.Timedelta(hours=1))]
    m = m.sort_values("invoice_date").drop_duplicates("return_idx").drop_duplicates("sale_idx")
    return pd.Index(m["sale_idx"]), pd.Index(m["return_idx"])


def clean(df: pd.DataFrame):
    log = [("Raw rows (both sheets)", len(df))]

    def step(name, mask_keep):
        nonlocal df
        removed = int((~mask_keep).sum())
        df = df[mask_keep]
        log.append((name, -removed))

    # The two sheets overlap in December 2010, so exact duplicates must go
    step("Exact duplicate rows removed", ~df.duplicated())
    step("Bad-debt adjustments (invoice starts with 'A') removed",
         ~df["invoice"].str.startswith("A"))
    step("Non-product lines (postage, fees, adjustments, tests, vouchers) removed",
         ~is_non_product(df["stock_code"]))

    is_return = df["invoice"].str.startswith("C")
    returns = df[is_return].copy()
    df = df[~is_return]
    log.append(("Cancelled / returned lines moved to returns table", -len(returns)))

    step("Lines with zero or negative price removed", df["unit_price"] > 0)
    step("Non-cancelled lines with zero or negative quantity removed", df["quantity"] > 0)
    bad_sales, bad_returns = entry_errors(df, returns)
    step("Order-entry errors removed (cancelled in full within 1 hour)", ~df.index.isin(bad_sales))
    returns = returns[~returns.index.isin(bad_returns)]
    log.append(("Matching cancellations of those errors removed from returns table", -len(bad_returns)))

    for t in (df, returns):
        t["revenue"] = (t["quantity"] * t["unit_price"]).round(2)
        t["customer_id"] = t["customer_id"].astype("Int64")
    returns["quantity"] = returns["quantity"].abs()
    returns["revenue"] = returns["revenue"].abs()

    df = df.copy()
    df["has_customer_id"] = df["customer_id"].notna()
    log.append(("**Clean sales rows**", len(df)))
    log.append(("Of which with a Customer ID (used for RFM and cohorts)", int(df["has_customer_id"].sum())))
    return df, returns, log


def save(sales, returns, log):
    PROCESSED.mkdir(parents=True, exist_ok=True)
    LOG.parent.mkdir(parents=True, exist_ok=True)

    sales.to_csv(PROCESSED / "sales.csv", index=False, date_format="%Y-%m-%d %H:%M:%S")
    returns.to_csv(PROCESSED / "returns.csv", index=False, date_format="%Y-%m-%d %H:%M:%S")

    if DB.exists():
        DB.unlink()
    with sqlite3.connect(DB) as con:
        for name, t in (("sales", sales), ("returns", returns)):
            t = t.copy()
            t["invoice_date"] = t["invoice_date"].dt.strftime("%Y-%m-%d %H:%M:%S")
            t.to_sql(name, con, index=False)
        con.execute("CREATE INDEX ix_sales_customer ON sales(customer_id)")
        con.execute("CREATE INDEX ix_sales_date ON sales(invoice_date)")

    lines = ["# Data Cleaning Log", "", "| Step | Rows |", "|---|---:|"]
    lines += [f"| {name} | {n:+,} |" if n < 0 else f"| {name} | {n:,} |" for name, n in log]
    LOG.write_text("\n".join(lines) + "\n", encoding="utf-8")
    for name, n in log:
        print(f"{n:>12,}  {name}")


if __name__ == "__main__":
    sales, returns, log = clean(load_raw())
    save(sales, returns, log)
