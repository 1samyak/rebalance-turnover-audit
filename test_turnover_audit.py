import unittest
import copy
from decimal import Decimal
from turnover_audit import analyze

class TestAudit(unittest.TestCase):
    def example(self):
        return {"starting_nav":1000,"starting_cash":100,"actual_ending_cash":50,"trades":[{"id":"a","asset":"A","side":"sell","notional":40},{"id":"b","asset":"B","side":"buy","notional":90}]}
    def test_reconcile(self):
        a=analyze(self.example());self.assertTrue(a["cash_reconciles"]);self.assertEqual(a["gross_trade_notional"],130)
        self.assertEqual(a["lesser_side_turnover_over_start_nav"],Decimal(".04"))
    def test_external_fee(self):
        d=self.example();d["net_external_cashflow"]=10;d["trades"][0]["fee"]=2
        a=analyze(d);self.assertEqual(a["expected_ending_cash"],58);self.assertFalse(a["cash_reconciles"])
    def test_round_tolerance(self):
        d=self.example();d["actual_ending_cash"]="50.01";self.assertTrue(analyze(d)["cash_reconciles"])
    def test_bad_side(self):
        d=self.example();d["trades"][0]["side"]="hold"
        with self.assertRaises(ValueError):analyze(d)
    def test_duplicate(self):
        d=self.example();d["trades"][1]["id"]="a"
        with self.assertRaises(ValueError):analyze(d)
    def test_overdraft(self):
        d=self.example();d["starting_cash"]=0;self.assertTrue(analyze(d)["ending_cash_negative"])
    def test_invalid_nav(self):
        d=self.example();d["starting_nav"]=0
        with self.assertRaises(ValueError):analyze(d)

if __name__ == "__main__":
    unittest.main()
