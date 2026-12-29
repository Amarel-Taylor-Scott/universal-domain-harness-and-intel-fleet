"""Self-contained controls for the field decision study."""

from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from engine import ALL, LAYERS, PATTERNS, cases, decide
from replay import permit_totals, score


class FieldDecisionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.records = list(cases())
        cls.one = {
            x["state"]: x for x in cls.records
            if x["family"] == "F08" and x["order"] == 0
        }

    def test_public_join(self):
        self.assertEqual(permit_totals(), {
            "issued_permit_numbers": 2874, "parcel_pairs": 27751,
            "same_permit_pairs": 3824, "different_permit_pairs": 23927,
            "permits_with_both_streams": 452,
            "ungrouped_review_inspection_pairs": 3152,
        })

    def test_authored_expectations(self):
        self.assertEqual(len(LAYERS), 10)
        self.assertEqual(len(PATTERNS), 44)
        self.assertEqual(len(self.records), 1584)
        for seed in (271226, 56):
            for case in cases(seed):
                self.assertEqual(
                    decide(case["request"], case["rows"]),
                    case["expected"],
                    (case["family"], case["state"], case["order"]),
                )

    def test_role_error_escapes_label_scoring(self):
        deficient = score(self.records, ALL ^ 4)
        self.assertEqual(deficient["label_correct"], 1584)
        self.assertEqual(deficient["with_sources"], 1512)

    def test_newest_only_loses_support(self):
        self.assertEqual(score(self.records, limit=1)["with_sources"], 938)
        self.assertEqual(score(self.records, limit=2)["with_sources"], 1584)
        sample = self.one["tie"]
        # Insert a newer, ineligible copy. A fixed depth of two no longer
        # contains both conflicting sources, even with a correct final rule.
        copy = dict(sample["rows"][0], key="EXTRA", issued=699, standing="Draft")
        expanded = dict(sample, rows=[copy, *sample["rows"]])
        self.assertEqual(score([expanded])["with_sources"], 1)
        self.assertEqual(score([expanded], limit=2)["with_sources"], 0)

    def test_timing_and_content(self):
        for name, expected in [
            ("time_only", "Use"), ("rev", "Confirm"),
            ("fresh_limit", "Use"), ("stale", "Hold"),
            ("proof_before_rev", "Hold"), ("rev_fixed", "Use"),
        ]:
            x = self.one[name]
            self.assertEqual(decide(x["request"], x["rows"])[0], expected, name)

    def test_priority_after_eligibility(self):
        x = self.one["scope_lost"]
        self.assertEqual(decide(x["request"], x["rows"]), x["expected"])
        self.assertNotEqual(decide(x["request"], x["rows"], ALL ^ 8), x["expected"])

    def test_invalid_mask(self):
        for m in (ALL + 1, -1):
            with self.assertRaises(ValueError):
                decide({}, [], m)


if __name__ == "__main__":
    unittest.main()
