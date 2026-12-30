"""Regression checks for the common score and pass-rate rules. Run with unittest."""

import unittest
from bench_score import WEIGHTS, aggregate


class Rules(unittest.TestCase):
    def setUp(self):
        self.x = dict(detail="observed", evidence="sample", status="PASS")
        self.items = [dict(id=k + "1", weight=v, rule="threshold", **self.x) for k, v in WEIGHTS.items()]
        self.cases = [dict(id="normal", **self.x)]
        self.gates = [dict(id="ID-01", **self.x)]

    def grade(self):
        return aggregate(self.items, self.cases, self.gates, ["normal"])

    def test_score_is_not_acceptance(self):
        self.assertEqual(self.grade()["verdict"], "PASS")
        self.gates[0]["status"] = "FAIL"
        r = self.grade()
        self.assertEqual((r["total"]["score"], r["verdict"]), (100, "FAIL"))

    def test_cannot_trade_a_dimension(self):
        self.items[0]["status"] = "MISSING"
        r = self.grade()
        self.assertEqual((r["total"]["score"], r["total"]["open"], r["verdict"]), (90, 0, "FAIL"))

    def test_unevaluated_not_normalized(self):
        self.items[1]["status"] = "PENDING"
        self.items[0]["status"] = "BLOCKED"
        r = self.grade()
        self.assertEqual((r["total"]["score"], r["total"]["open"], r["verdict"]), (75, 25, "PENDING"))

    def test_no_denominator_is_not_zero_percent(self):
        self.cases[0]["status"] = "INVALID"
        r = self.grade()
        self.assertIsNone(r["valid_cases"]["pct"])
        self.assertEqual(r["verdict"], "PENDING")

    def test_duplicate_or_incomplete(self):
        self.items.append(self.items[0])
        self.assertRaises(ValueError, self.grade)
        self.items.pop()
        self.cases.clear()
        self.assertRaises(ValueError, self.grade)

    def test_missing_evidence(self):
        self.items[0]["evidence"] = ""
        self.assertRaises(ValueError, self.grade)

    def test_control_cannot_replace_product(self):
        self.cases[0]["status"] = "CONTROL"
        self.assertRaises(ValueError, self.grade)

    def test_bad_total(self):
        self.items[0]["weight"] = 9
        self.assertRaises(ValueError, self.grade)

    def test_exact_threshold(self):
        self.items[0]["weight"] = 6
        self.items.append(dict(self.items[0], id="R2", weight=4, status="FAIL"))
        self.assertEqual(self.grade()["verdict"], "PASS")
        self.items[0]["weight"] = 5.999
        self.items[-1]["weight"] = 4.001
        self.assertEqual(self.grade()["verdict"], "FAIL")


if __name__ == "__main__":
    unittest.main()
