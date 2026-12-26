import csv
import unittest
from pathlib import Path

from gasinsight.delta import classify, parse


class TestDelta(unittest.TestCase):
    def test_release_guard(self):
        with self.assertRaisesRegex(ValueError, "checksum"):
            parse(b"wrong release")

    def test_sector_gate(self):
        with (Path(__file__).parent / "fixtures/sample.csv").open() as stream:
            rows = list(csv.reader(stream))[1:]
        valid, rejected = classify(rows)
        self.assertEqual((len(valid), len(rejected)), (4, 0))
        self.assertEqual(valid[0][6], 1000)
        self.assertIsNone(valid[-1][-2])
        valid, rejected = classify(rows + rows[:1])
        self.assertEqual(len(valid), 2)
        self.assertEqual([item[1] for item in rejected], [1, 3])
