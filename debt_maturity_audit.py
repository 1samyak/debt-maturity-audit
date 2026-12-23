"""Audit principal maturity schedules, debt coverage and near-term concentration."""

from __future__ import annotations

import argparse
import json
import sys
from datetime import date
from decimal import Decimal, InvalidOperation


def number(value, label):
    if isinstance(value, bool) or value is None:
        raise ValueError(f"{label}: expected a finite number")
    try:
        result = Decimal(str(value))
    except (InvalidOperation, ValueError, TypeError):
        raise ValueError(f"{label}: expected a finite number") from None
    if not result.is_finite():
        raise ValueError(f"{label}: expected a finite number")
    return result


def nonnegative(value, label):
    result = number(value, label)
    if result < 0:
        raise ValueError(f"{label}: cannot be negative")
    return result


def iso(value):
    if not isinstance(value, str):
        raise ValueError("date must be YYYY-MM-DD")
    parsed = date.fromisoformat(value)
    if str(parsed) != value:
        raise ValueError("date must be YYYY-MM-DD")
    return parsed


def identifier(value, label):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{label}: nonempty text required")
    return value.strip()


def analyze(data):
    as_of=iso(data["as_of"])
    gross_debt=nonnegative(data["reported_principal"],"reported_principal")
    tolerance=nonnegative(data.get("tolerance","0.01"),"tolerance")
    rows=data["maturities"]
    if not isinstance(rows,list):
        raise ValueError("maturities must be a list")
    buckets={"overdue_or_due_today":Decimal(0),"1_to_365_days":Decimal(0),
             "366_to_730_days":Decimal(0),"731_to_1825_days":Decimal(0),"later":Decimal(0)}
    ids=set()
    by_lender={}
    for row in rows:
        key=identifier(row["payment_id"],"payment_id")
        lender=identifier(row["lender"],"lender")
        if key in ids:
            raise ValueError("duplicate payment_id")
        ids.add(key)
        days=(iso(row["due_date"])-as_of).days
        principal=nonnegative(row["principal"],"principal")
        bucket=("overdue_or_due_today" if days<=0 else "1_to_365_days" if days<=365 else
                "366_to_730_days" if days<=730 else "731_to_1825_days" if days<=1825 else "later")
        buckets[bucket]+=principal
        by_lender[lender]=by_lender.get(lender,Decimal(0))+principal
    scheduled=sum(buckets.values(),Decimal(0))
    residual=gross_debt-scheduled
    due_near=buckets["overdue_or_due_today"]+buckets["1_to_365_days"]
    cash=nonnegative(data["unrestricted_cash"],"unrestricted_cash")
    return {"as_of":str(as_of),"buckets":buckets,"reported_principal":gross_debt,
            "scheduled_principal":scheduled,"unscheduled_principal":residual,
            "reconciled":abs(residual)<=tolerance,
            "near_term_principal":due_near,"near_term_fraction":due_near/scheduled if scheduled>0 else None,
            "unrestricted_cash":cash,"cash_to_near_term_principal":cash/due_near if due_near>0 else None,
            "lender_principal":by_lender,"largest_lender_fraction":max(by_lender.values())/scheduled if scheduled>0 else None}

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", help="JSON input file, or - for stdin")
    args = parser.parse_args(argv)
    try:
        if args.input == "-":
            data = json.load(sys.stdin, parse_float=Decimal)
        else:
            with open(args.input, encoding="utf-8") as stream:
                data = json.load(stream, parse_float=Decimal)
        if not isinstance(data, dict):
            raise ValueError("expected a JSON object")
        report = analyze(data)
        print(json.dumps(report, default=str, indent=2, sort_keys=True))
    except (OSError, KeyError, TypeError, ValueError, ArithmeticError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
