import unittest

from gasinsight.features import REV, panel
from gasinsight.ingestion.boundaries import check


def row(year, meters=1, sector="domestic"):
    return REV, year, "A", "", "", sector, meters, (year - 2020) / 1e6


class TestPanel(unittest.TestCase):
    def test_prior_only(self):
        rows = [row(y) for y in range(2022, 2026)] + [row(2024, 0, "other")]
        result = panel(rows[::-1], {"A": "District"})
        self.assertEqual(result[-1]["lag1_kwh"], 4)
        self.assertEqual(result[-1]["prior3_mean_kwh"], 3)
        self.assertIsNone(result[0]["ons_name_2025"])
        self.assertIsNone(result[-2]["target_kwh"])

    def test_gap(self):
        result = panel([row(2023), row(2025)], {"A": "District"})
        self.assertIsNone(result[-1]["lag1_kwh"])

    def test_boundary_gate(self):
        feature = {"properties": {"LAD25CD": "A"}, "geometry": {
            "type": "Polygon", "coordinates": [[[0, 0], [1, 0], [0, 1], [0, 0]]]}}
        payload = {"type": "FeatureCollection", "features": [feature]}
        check(payload, {"A": "District"})
        for features in ([], [feature, feature], [dict(feature, geometry=None)]):
            with self.assertRaises(ValueError):
                check(dict(payload, features=features), {"A": "District"})
