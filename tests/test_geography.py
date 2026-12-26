import unittest

from gasinsight.geography import metrics, polygons


class TestMap(unittest.TestCase):
    def test_zero_and_units(self):
        pairs = metrics([("X", "domestic", 0, 0), ("X", "non_domestic", 20, 1)], ["X"])
        self.assertIsNone(pairs["X", "domestic"][2])
        self.assertEqual(pairs["X", "non_domestic"][2], 50000)

    def test_join_cardinality(self):
        row = ("X", "domestic", 1, 2)
        for rows in ([row], [row, row], [row, ("Y", "non_domestic", 1, 2)]):
            with self.assertRaises(ValueError):
                metrics(rows, ["X"])

    def test_checksum(self):
        with self.assertRaises(ValueError):
            polygons(b"bad", {})
