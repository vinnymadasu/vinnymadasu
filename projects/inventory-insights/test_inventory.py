import unittest
from inventory import analyze

class InventoryTests(unittest.TestCase):
    def row(self, sku="A", stock="2", reorder_point="5", cost="1.50"):
        return dict(sku=sku, name="Example", stock=stock, reorder_point=reorder_point, unit_cost=cost)

    def test_reorder_and_value(self):
        result = analyze([self.row(), self.row("B", "10", "5")])
        self.assertEqual(result["total_value"], "18.00")
        self.assertEqual(result["reorder_count"], 1)
        self.assertEqual(result["items"][0]["reorder_units"], 3)

    def test_empty(self):
        self.assertEqual(analyze([])["total_value"], "0.00")

    def test_duplicates(self):
        with self.assertRaises(ValueError):
            analyze([self.row(), self.row("a")])

    def test_non_finite(self):
        with self.assertRaises(ValueError):
            analyze([self.row(cost="NaN")])

    def test_negative_stock(self):
        with self.assertRaises(ValueError):
            analyze([self.row(stock="-1")])
