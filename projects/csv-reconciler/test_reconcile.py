import unittest
from reconcile import reconcile

def row(key, amount):
    return dict(transaction_id=key, amount=amount)

class ReconciliationTests(unittest.TestCase):
    def test_all_categories(self):
        report = reconcile([row("1", "5.00"), row("2", "6"), row("3", "7")],
                           [row("1", "5"), row("2", "8"), row("4", "9")])
        self.assertEqual(report["matched"], 1)
        self.assertEqual([e["status"] for e in report["exceptions"]],
                         ["AMOUNT_MISMATCH", "MISSING_RIGHT", "MISSING_LEFT"])
    def test_duplicate(self):
        with self.assertRaises(ValueError):
            reconcile([row("1", "5"), row("1", "5")], [])
    def test_invalid(self):
        with self.assertRaises(ValueError):
            reconcile([row("1", "Infinity")], [])
    def test_empty(self):
        self.assertEqual(reconcile([], [])["exception_count"], 0)
