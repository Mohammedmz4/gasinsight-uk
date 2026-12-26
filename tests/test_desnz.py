import csv
import hashlib
import io
import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from gasinsight.ingestion.desnz import ingest, profile

SAMPLE = Path(__file__).parent / "fixtures/sample.csv"
RAW = SAMPLE.read_bytes()


class TestIngest(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name) / "landing"

    def test_csv_and_missing(self):
        result = profile(b"\xef\xbb\xbf" + RAW)
        self.assertEqual(result["years"], {"2005": 1, "2006": 1})
        self.assertEqual(result["distinct_codes"], 1)
        self.assertEqual(result["missing"]["Domestic_mean_consumption_KWh_per_meter"], 1)
        self.assertEqual(result["zero_all_meters"], 1)

    def test_publisher_encoding(self):
        data = RAW.replace(b"Town, East", "Ynys Môn, King’s".encode("cp1252"))
        path = self.root.parent / "publisher.csv"
        path.write_bytes(data)
        result = ingest(self.root, path)
        self.assertEqual(result["encoding"], "cp1252")
        self.assertEqual((self.root / result["file"]).read_bytes(), data)
        self.assertEqual(profile(RAW)["encoding"], "utf-8-sig")

    def test_reconciliation(self):
        data = RAW.replace(b",2,0,2,", b",2,0,2.000005,")
        result = profile(data)
        self.assertEqual(result["max_absolute_gap"]["consumption_GWh"], "0.000005")
        self.assertEqual(result["totals_checked"]["meters_thousands"], 2)
        partial = profile(data.replace(b",2,0,2.", b",,0,2."))
        self.assertEqual(partial["totals_checked"]["consumption_GWh"], 1)

    def test_invalid(self):
        for data in (
            b"<html>",
            RAW.splitlines()[0],
            RAW + b"too,short",
            RAW + b'"broken',
            RAW.replace(b"2005", b"2026"),
            RAW.replace(b"TEST1", b" "),
            RAW.replace(b"2000", b"NaN"),
            b"\xff",
        ):
            with self.subTest(data=data[-20:]), self.assertRaises((ValueError, csv.Error)):
                profile(data)

    def test_warnings(self):
        result = profile(RAW.replace(b"2006", b"2005").replace(b"2000", b"[x]"))
        self.assertEqual(result["duplicate_key_excess"], 1)
        self.assertEqual(len(result["unparsed_measures"]), 2)

    def test_rerun_and_revision(self):
        first = ingest(self.root, SAMPLE)
        second = ingest(self.root, SAMPLE)
        self.assertEqual(first["sha256"], hashlib.sha256(RAW).hexdigest())
        self.assertIsNone(first["retrieved_at_utc"])
        self.assertEqual(second["status"], "unchanged")
        self.assertEqual(len(list(self.root.glob("*.csv"))), 1)
        revision = self.root.parent / "revision.csv"
        revision.write_bytes(RAW.replace(b"2000", b"2100"))
        self.assertEqual(ingest(self.root, revision)["status"], "landed")
        self.assertEqual((self.root / first["file"]).read_bytes(), RAW)
        self.assertEqual(len(list(self.root.glob("*.json"))), 3)
        manifest = self.root / (first["run_id"] + ".json")
        self.assertEqual(json.loads(manifest.read_text()), first)

    def test_corrupt_snapshot(self):
        result = ingest(self.root, SAMPLE)
        (self.root / result["file"]).write_bytes(b"damaged")
        with self.assertRaisesRegex(ValueError, "integrity"):
            ingest(self.root, SAMPLE)

    @patch("gasinsight.ingestion.desnz.urlopen")
    def test_partial_download(self, fetch):
        fetch.return_value = io.BytesIO(RAW)
        with self.assertRaisesRegex(ValueError, "Incomplete"):
            ingest(self.root)
        self.assertFalse(self.root.exists())

    @patch("gasinsight.ingestion.desnz.urlopen")
    def test_download(self, fetch):
        header, row, _ = RAW.splitlines(keepends=True)
        fetch.return_value = io.BytesIO(header + b"".join(
            row.replace(b"2005", str(y).encode()) for y in range(2005, 2026)
        ))
        result = ingest(self.root)
        self.assertEqual(result["rows"], 21)
        self.assertTrue(result["retrieved_at_utc"].endswith("+00:00"))
