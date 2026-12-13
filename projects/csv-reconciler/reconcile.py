"""Compare two transaction CSVs; report missing and mismatched records."""
import argparse
import csv
import json
from decimal import Decimal, InvalidOperation

def index(rows):
    result = {}
    for row in rows:
        key = row["transaction_id"].strip()
        if not key or key in result:
            raise ValueError(f"Missing or duplicate transaction ID: {key}")
        try:
            amount = Decimal(row["amount"])
        except (InvalidOperation, TypeError) as exc:
            raise ValueError(f"Invalid amount for {key}") from exc
        if not amount.is_finite():
            raise ValueError(f"Non-finite amount for {key}")
        result[key] = amount
    return result

def reconcile(left, right):
    a, b = index(left), index(right)
    exceptions = []
    matches = 0
    for key in sorted(a.keys() | b.keys()):
        if key not in a:
            status = "MISSING_LEFT"
        elif key not in b:
            status = "MISSING_RIGHT"
        elif a[key] != b[key]:
            status = "AMOUNT_MISMATCH"
        else:
            matches += 1
            continue
        exceptions.append({"transaction_id": key, "status": status,
                           "left": str(a[key]) if key in a else None,
                           "right": str(b[key]) if key in b else None})
    return {"matched": matches, "exception_count": len(exceptions), "exceptions": exceptions}

def load(path):
    with open(path, encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        if not {"transaction_id", "amount"}.issubset(reader.fieldnames or []):
            raise ValueError("CSV must contain transaction_id and amount")
        return list(reader)

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("left")
    p.add_argument("right")
    args = p.parse_args()
    try:
        report = reconcile(load(args.left), load(args.right))
        print(json.dumps(report, indent=2))
    except (OSError, ValueError, KeyError, AttributeError) as exc:
        p.exit(2, f"Error: {exc}\n")

if __name__ == "__main__":
    main()
