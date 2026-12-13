"""Generate reorder recommendations and inventory metrics from a CSV."""
import argparse
import csv
import json
from decimal import Decimal, InvalidOperation

REQUIRED = {"sku", "name", "stock", "reorder_point", "unit_cost"}

def analyze(rows):
    items = []
    seen = set()
    for row in rows:
        sku = row["sku"].strip().upper()
        name = row["name"].strip()
        if not sku or not name or sku in seen:
            raise ValueError(f"Missing name/SKU or duplicate SKU: {sku}")
        seen.add(sku)
        try:
            stock = int(row["stock"])
            threshold = int(row["reorder_point"])
            cost = Decimal(row["unit_cost"])
        except (ValueError, InvalidOperation) as exc:
            raise ValueError(f"Invalid numeric value for {sku}") from exc
        if stock < 0 or threshold < 0 or not cost.is_finite() or cost < 0:
            raise ValueError(f"Negative or non-finite value for {sku}")
        value = stock * cost
        items.append({"sku": sku, "name": name, "stock": stock,
                      "reorder_point": threshold, "inventory_value": str(value.quantize(Decimal("0.01"))),
                      "reorder_units": max(0, threshold - stock),
                      "status": "REORDER" if stock < threshold else "OK"})
    return {"sku_count": len(items), "stock_units": sum(i["stock"] for i in items),
            "total_value": str(sum((Decimal(i["inventory_value"]) for i in items), Decimal("0.00"))),
            "reorder_count": sum(i["status"] == "REORDER" for i in items),
            "items": sorted(items, key=lambda i: (-i["reorder_units"], i["sku"]))}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_file")
    args = parser.parse_args()
    try:
        with open(args.csv_file, newline="", encoding="utf-8-sig") as handle:
            reader = csv.DictReader(handle)
            if not REQUIRED.issubset(reader.fieldnames or []):
                raise ValueError(f"Required columns: {', '.join(sorted(REQUIRED))}")
            print(json.dumps(analyze(reader), indent=2))
    except (OSError, ValueError, TypeError, KeyError) as exc:
        parser.exit(2, f"Error: {exc}\n")

if __name__ == "__main__":
    main()
