import unittest

from gasinsight.epc_analysis import estimate, join
from gasinsight.ingestion.epc import HEADER, parse_rows


class TestEPC(unittest.TestCase):
    def test_contract(self):
        row = ["E00000001", "Example", "60", "59", "65", "78", "88"]
        head = [[], [], [], HEADER]
        parsed = parse_rows(head + [row])
        self.assertEqual(parsed[row[0]]["All Dwellings"], 60)
        for bad in ([row, row], [row[:2]+[""]+row[3:]], [row[:3]]):
            with self.assertRaises(ValueError):
                parse_rows(head + bad)

    def test_join(self):
        epc = {"A": {"All Dwellings": 68}}
        row = ("A", "Example", 0, 0)
        self.assertIsNone(join([row], epc)[0]["kwh"])
        for rows in ([], [row, row], [("B", "Example", 1, 1)]):
            with self.assertRaises(ValueError):
                join(rows, epc)

    def test_region_intercepts(self):
        rows = [dict(region=g, score=x, meters=x, kwh=offset-2*x)
                for g, offset in [("A", 50), ("B", 100)] for x in (1, 2, 4)]
        for weighted in (True, False):
            result = estimate(rows, True, weighted)
            self.assertAlmostEqual(result["slope"], -2)
            self.assertAlmostEqual(result["hc1_se"], 0)
