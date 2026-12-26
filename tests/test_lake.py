import sqlite3
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from gasinsight.ingestion.desnz import ingest
from gasinsight.lake import build

RAW = (Path(__file__).parent / "fixtures/sample.csv").read_bytes()


class TestLake(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.path = self.root / "lake.sqlite"
        self.db = sqlite3.connect(self.path)
        self.addCleanup(self.db.close)

    def stage(self, raw):
        source = self.root / "source.csv"
        source.write_bytes(raw)
        meta = ingest(self.root, source)
        return self.root / (meta["run_id"] + ".json")

    def test_rerun_and_revision(self):
        manifest = self.stage(RAW)
        self.assertEqual(build(manifest, self.path)["status"], "passed")
        self.assertTrue(build(manifest, self.path)["reused"])
        self.assertEqual(self.db.execute(
            "SELECT meters,kwh_per_meter FROM gold WHERE sector='domestic' ORDER BY year"
        ).fetchall(), [(1000, 2000), (0, None)])
        build(self.stage(RAW.replace(b"TEST1", b"TEST2")), self.path)
        for table, expected in [("bronze", 4), ("silver", 8), ("gold", 8)]:
            self.assertEqual(self.db.execute(f"SELECT count(*) FROM {table}").fetchone()[0],
                             expected)

    def test_gate(self):
        for raw, count in [
            (RAW.replace(b"2006", b"2005"), 2),
            (RAW.replace(b",2,0,2,", b",2,0,3,"), 1),
            (RAW.replace(b",1,0,1,", b",,0,1,"), 1),
            (RAW.replace(b",1,0,1,", b",-1,0,-1,"), 1),
        ]:
            manifest = self.stage(raw)
            result = build(manifest, self.path)
            self.assertEqual(result["status"], "blocked")
            self.assertEqual(result["rejected"], count)
            self.assertEqual(build(manifest, self.path)["status"], "blocked")
        for table, expected in [("bronze", 8), ("quarantine", 5), ("silver", 0), ("gold", 0)]:
            self.assertEqual(self.db.execute(f"SELECT count(*) FROM {table}").fetchone()[0],
                             expected)

    def test_checksum(self):
        manifest = self.stage(RAW)
        next(p for p in self.root.glob("*.csv") if p.stem != "source").write_bytes(b"bad")
        with self.assertRaisesRegex(ValueError, "checksum"):
            build(manifest, self.path)

    def test_weighted_mean(self):
        extra = RAW.splitlines()[1].replace(b"TEST1", b"TEST2").replace(b",1,0,1,", b",3,0,3,")
        build(self.stage(RAW + extra + b"\n"), self.path)
        self.assertEqual(self.db.execute(
            "SELECT kwh_per_meter FROM gold WHERE year=2005 AND sector='domestic'"
        ).fetchone()[0], 1000)
