import unittest
import json
from copy import deepcopy
from decimal import Decimal
from pathlib import Path

from debt_maturity_audit import analyze


class TestReport(unittest.TestCase):
    def fixture(self):
        return json.loads(Path(__file__).with_name("example.json").read_text())

    def test_reconciled(self):
        r=analyze(self.fixture());self.assertTrue(r["reconciled"]);self.assertEqual(r["near_term_principal"],Decimal(350))
    def test_cash_coverage(self):
        self.assertEqual(analyze(self.fixture())["cash_to_near_term_principal"],Decimal(120)/350)
    def test_lender_concentration(self):
        self.assertEqual(analyze(self.fixture())["largest_lender_fraction"],Decimal(".65"))
    def test_incomplete(self):
        d=self.fixture();d["maturities"].pop()
        r=analyze(d);self.assertFalse(r["reconciled"]);self.assertEqual(r["unscheduled_principal"],Decimal(400))
    def test_duplicate(self):
        d=self.fixture();d["maturities"].append(d["maturities"][0])
        with self.assertRaises(ValueError):analyze(d)
    def test_negative_payment(self):
        d=self.fixture();d["maturities"][0]["principal"]=-1
        with self.assertRaises(ValueError):analyze(d)
    def test_bounds(self):
        d=self.fixture();d["maturities"]=[{"payment_id":"1","lender":"L","due_date":"2027-12-31","principal":10},{"payment_id":"2","lender":"L","due_date":"2028-01-01","principal":20}]
        r=analyze(d);self.assertEqual(r["buckets"]["1_to_365_days"],Decimal(10));self.assertEqual(r["buckets"]["366_to_730_days"],Decimal(20))
    def test_empty_debt(self):
        d=self.fixture();d["maturities"]=[];d["reported_principal"]=0
        r=analyze(d);self.assertIsNone(r["near_term_fraction"]);self.assertIsNone(r["cash_to_near_term_principal"])

if __name__ == "__main__":
    unittest.main()
