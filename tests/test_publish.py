import sqlite3
import unittest
from unittest.mock import Mock

from gasinsight.delta import REV, publish
from gasinsight.geography import GEO


class TestPublish(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        self.addCleanup(self.db.close)
        self.spark = Mock()
        self.spark.sql.side_effect = self.execute_count

    def execute_count(self, sql):
        # Execute the actual post-MERGE SQL on a pre-populated target.
        if sql.startswith("SELECT"):
            result = Mock()
            result.first.return_value = self.db.execute(sql).fetchone()
            return result

    def test_existing_geometry_retry(self):
        self.db.executescript("""
            CREATE TABLE districts (revision TEXT, code TEXT);
            CREATE TABLE gi_incoming (revision TEXT, code TEXT);
        """)
        self.db.executemany("INSERT INTO gi_incoming VALUES (?, ?)",
                            [(GEO, str(i)) for i in range(350)])
        self.db.execute("INSERT INTO districts SELECT * FROM gi_incoming")
        self.db.execute("INSERT INTO districts VALUES ('older', 'A')")
        for _ in range(2):
            publish(self.spark, Mock(), "districts", "revision code", 350)
        self.db.execute("DELETE FROM districts WHERE code='1'")
        with self.assertRaisesRegex(ValueError, "349 rows"):
            publish(self.spark, Mock(), "districts", "revision code", 350)

    def test_join_requires_both_revisions(self):
        self.db.execute("CREATE TABLE facts (revision, geometry_revision, code, sector)")
        self.db.execute("INSERT INTO facts VALUES (?, ?, 'A', 'domestic')", (REV, GEO))
        self.db.execute("CREATE TABLE gi_incoming AS SELECT * FROM facts")
        self.db.execute("INSERT INTO facts VALUES (?, 'old', 'A', 'domestic')", (REV,))
        self.db.execute("INSERT INTO facts VALUES ('old', ?, 'A', 'domestic')", (GEO,))
        publish(self.spark, Mock(), "facts", "revision geometry_revision code sector", 1)
