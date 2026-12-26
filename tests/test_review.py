import unittest

from gasinsight.review import deviations, review, training


class TestReview(unittest.TestCase):
    def test_training_excludes_later_outcomes(self):
        series = {y: (y-2014, 10, "A") for y in range(2015, 2026)}
        pairs = training({"A": series}, 2019)
        self.assertEqual(len(pairs), 3)
        series[2020] = (999, 1, "A")
        self.assertEqual(training({"A": series}, 2019), pairs)

    def test_common_change_and_gap(self):
        data = {"A": {2023: (2,), 2024: (4,)}, "B": {2024: (5,)}}
        self.assertEqual(deviations(data, 2024)["A"][2], 0)
        self.assertNotIn("B", deviations(data, 2024))

    def test_review_cutoff_is_frozen(self):
        data = {c: {y: (100, 20, c) for y in range(2020, 2026)} for c in "ABC"}
        data["A"][2025] = (150, 20, "A")
        results = review(data, "domestic")
        self.assertEqual([r["code"] for r in results if r["flagged"]], ["A"])
        self.assertTrue(all(r["threshold"] == 0 for r in results))
