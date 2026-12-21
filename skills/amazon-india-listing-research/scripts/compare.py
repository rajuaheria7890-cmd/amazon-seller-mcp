"""Compare two complete periods from a normalized, private Amazon.in CSV."""
import argparse
import csv
import json
import re
from decimal import Decimal, ROUND_HALF_UP

FIELDS = ("period", "asin", "sessions", "units", "sales_inr")


def display(value):
    return str(value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def parse(row):
    period, asin, sessions, units, sales = [row[k].strip() for k in FIELDS]
    asin = asin.upper()
    if period not in ("previous", "current") or not re.fullmatch("[A-Z0-9]{10}", asin):
        raise ValueError("Check period or child ASIN")
    for value in (sessions, units):
        if value and not re.fullmatch("[0-9]{1,12}", value):
            raise ValueError("Use nonnegative whole counts")
    if sales and not re.fullmatch(r"[0-9]{1,12}(?:\.[0-9]{1,2})?", sales):
        raise ValueError("Use plain INR with up to two decimals")
    s, u = (int(v) if v else None for v in (sessions, units))
    return period, asin, {"sessions": s, "units": u, "sales_inr": Decimal(sales) if sales else None,
                          "units_per_100_sessions": Decimal(100 * u) / s if s and u is not None else None}


def compare(stream):
    reader = csv.DictReader(stream, strict=True)
    if tuple(reader.fieldnames or ()) != FIELDS:
        raise ValueError("Expected header " + ",".join(FIELDS))
    groups = {}
    for row in reader:
        if None in row or None in row.values():
            raise ValueError(f"Wrong column count at line {reader.line_num}")
        try:
            period, asin, metrics = parse(row)
        except ValueError as exc:
            raise ValueError(f"Line {reader.line_num} - {exc}") from None
        pair = groups.setdefault(asin, {})
        if period in pair:
            raise ValueError(f"Duplicate child and period at line {reader.line_num}")
        pair[period] = metrics
    if not groups:
        raise ValueError("No observations")
    result = []
    for asin, pair in sorted(groups.items()):
        a, b = pair.get("previous", {}), pair.get("current", {})
        flags = []
        for name in ("previous", "current"):
            if name not in pair:
                flags.append(name + "_missing")
            elif pair[name]["sessions"] == 0:
                flags.append(name + "_zero_sessions")
            if name in pair and any(pair[name][k] is None for k in FIELDS[2:]):
                flags.append(name + "_partial")
        changes = {}
        for key in ("sessions", "units", "sales_inr", "units_per_100_sessions"):
            changes[key] = None if a.get(key) is None or b.get(key) is None else b[key] - a[key]
        result.append({"asin": asin, "previous": a or None, "current": b or None,
                       "change": changes, "flags": flags})
    return result


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("file")
    args = cli.parse_args()
    try:
        with open(args.file, encoding="utf-8-sig", newline="") as source:
            print(json.dumps(compare(source), indent=2, default=display))
    except (OSError, ValueError, csv.Error) as exc:
        cli.exit(2, ("Cannot read input file" if isinstance(exc, (OSError, UnicodeError)) else str(exc)) + "\n")
