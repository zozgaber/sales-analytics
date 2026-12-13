# Data Cleaning Log

| Step | Rows |
|---|---:|
| Raw rows (both sheets) | 1,067,371 |
| Exact duplicate rows removed | -34,335 |
| Bad-debt adjustments (invoice starts with 'A') removed | -6 |
| Non-product lines (postage, fees, adjustments, tests, vouchers) removed | -5,809 |
| Cancelled / returned lines moved to returns table | -17,914 |
| Lines with zero or negative price removed | -5,964 |
| Non-cancelled lines with zero or negative quantity removed | 0 |
| Order-entry errors removed (cancelled in full within 1 hour) | -985 |
| Matching cancellations of those errors removed from returns table | -985 |
| **Clean sales rows** | 1,002,358 |
| Of which with a Customer ID (used for RFM and cohorts) | 775,597 |
