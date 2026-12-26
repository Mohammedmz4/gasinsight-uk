import unittest

from gasinsight.ingestion.ons import audit, lookup

FEATURE = {"attributes": {"LAD25CD": "E00000001", "LAD25NM": "Example"}}
ROW = ["2025", "E00000001", "Region", "Old name"]


class TestGeography(unittest.TestCase):
    def test_incomplete_or_duplicate(self):
        for data in ({"error": "failed"}, {"features": []},
                     {"features": [FEATURE], "exceededTransferLimit": True},
                     {"features": [FEATURE, FEATURE]}):
            with self.assertRaises(ValueError):
                lookup(data)

    def test_code_match_only(self):
        names = lookup({"features": [FEATURE]})
        report, joined = audit([ROW, ["2015", *ROW[1:]]], names)
        self.assertEqual(report["same_codes_as_2025"], ["2015", "2025"])
        self.assertEqual(joined[0]["ons_name"], "Example")
        report, joined = audit([ROW], {"E00000002": "Old name"})
        self.assertFalse(joined)
        self.assertEqual(report["gas_only"], ["E00000001"])
        self.assertEqual(report["ons_only"], ["E00000002"])

    def test_duplicate_gas(self):
        with self.assertRaisesRegex(ValueError, "Duplicate gas"):
            audit([ROW, ROW], {})
