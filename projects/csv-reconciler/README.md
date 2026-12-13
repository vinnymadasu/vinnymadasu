# CSV Reconciler

Compare ledger and settlement CSVs using transaction IDs and decimal amounts. Reports missing records and mismatched amounts, while rejecting duplicates and invalid values.

## Run

```bash
python3 reconcile.py ledger.csv settlements.csv
python3 -m unittest -v
```

Synthetic example data only. Not an audited financial system.
