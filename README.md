# Debt maturity audit

A debt schedule can balance overall and still hide maturity concentration. This program sums contractual principal by due date and lender, reconciles the total against reported outstanding principal, and calculates how unrestricted cash compares with near-term principal.

```sh
python debt_maturity_audit.py example.json
```

The supplied [example](example.json) is deliberately small:

| Bucket, measured from 2026-12-31 | Principal |
| --- | ---: |
| Overdue or due today | 50 |
| 1–365 days | 300 |
| 366–730 days | 250 |
| 731–1,825 days | 0 |
| Later | 400 |

Total reported principal and the schedule both equal 1,000. The report shows 350 due within 365 days (120 unrestricted cash in the same input unit) and largest-lender concentration of 65%. These are descriptive quantities, not a credit rating.

Use already-outstanding balances and explicit repayment IDs. Principal is a nonnegative amount and identifiers must be unique. Include overdue payments only when principal is still outstanding. Bucket boundaries are exact elapsed days, including leap years, not calendar-year anniversaries. A schedule residual remains visible even if other metrics are available.

This does not forecast interest payments, committed credit lines, new refinancing, covenants or debt capacity. Cash coverage is against principal only; currencies and scales must be aligned by the caller.

Python 3.10+ without dependencies. JSON uses decimal strings. Run `python -m unittest -v`; MIT.
