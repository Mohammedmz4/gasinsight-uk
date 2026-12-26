import unittest

from gasinsight.analysis import describe, predictions, scores


class TestAnalysis(unittest.TestCase):
    def test_weighting(self):
        row = describe([(1, 0.001), (3, 0.009), (0, 0)])
        self.assertEqual(row["district_median"], 2000)
        self.assertAlmostEqual(row["kwh_per_meter"], 2500)
        self.assertEqual(row["zero_meter_areas"], 1)
        self.assertIsNone(describe([(0, 0)])["kwh_per_meter"])

    def test_cutoff_and_gap(self):
        h = {2015: 1, 2016: 2, 2017: 6, 2018: 999, 2019: 900}
        self.assertEqual(predictions(h, 2018), {"previous": 6, "mean3": 3, "lag3": 1})
        h[2016] = None
        self.assertEqual(predictions(h, 2018), {})

    def test_metrics(self):
        result = scores([(1, 3), (-3, 1)])
        self.assertEqual(result["mae"], 2)
        self.assertEqual(result["weighted_mae"], 1.5)
        self.assertAlmostEqual(result["weighted_rmse"], 3**0.5)
