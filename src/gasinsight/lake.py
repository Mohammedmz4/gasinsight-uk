"""Local SQLite implementation of the annual batch, keyed by source hash."""

import argparse
import csv
import hashlib
import io
import json
import sqlite3
from collections import Counter
from contextlib import closing
from decimal import Decimal, InvalidOperation
from pathlib import Path

from gasinsight.ingestion.desnz import HEADER, YEARS

DDL = """
CREATE TABLE IF NOT EXISTS runs(
 revision TEXT PRIMARY KEY, run_id TEXT, status TEXT, checked INTEGER,
 rejected INTEGER, created_utc TEXT DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS bronze(
 revision TEXT, record INTEGER, raw_json TEXT, PRIMARY KEY(revision,record));
CREATE TABLE IF NOT EXISTS quarantine(
 revision TEXT, record INTEGER, run_id TEXT, reason TEXT, PRIMARY KEY(revision,record));
CREATE TABLE IF NOT EXISTS silver(
 revision TEXT, year INTEGER, code TEXT, region TEXT, area TEXT, sector TEXT,
 meters INTEGER, gwh REAL, mean_kwh REAL, median_kwh REAL,
 PRIMARY KEY(revision,year,code,sector));
CREATE TABLE IF NOT EXISTS gold(
 revision TEXT, year INTEGER, sector TEXT, areas INTEGER, zero_meter_areas INTEGER,
 meters INTEGER, gwh REAL, kwh_per_meter REAL, PRIMARY KEY(revision,year,sector));
"""


def transform(row):
    year, code, region, area = (v.strip() for v in row[:4])
    if year not in YEARS or any(v in ("", "Not set") for v in (code, region, area)):
        raise ValueError("invalid geography or year")
    values = []
    for name, value in zip(HEADER[4:], row[4:]):
        if len(values) >= 6 and value.strip() in ("", "Not set"):
            values.append(None)
            continue
        try:
            number = Decimal(value)
        except InvalidOperation:
            raise ValueError(f"missing or invalid {name}") from None
        if not number.is_finite() or number < 0 or number > 10**15:
            raise ValueError(f"out of range {name}")
        values.append(number)
    meters = [v * 1000 for v in values[:3]]
    if any(v != int(v) for v in meters) or meters[0] + meters[1] != meters[2]:
        raise ValueError("fractional or inconsistent meter counts")
    if abs(values[3] + values[4] - values[5]) > Decimal("0.000005"):
        raise ValueError("consumption totals disagree")
    for i, sector in enumerate(("domestic", "non_domestic")):
        if not meters[i] and values[3 + i]:
            raise ValueError("consumption without meters")
        mean, median = values[6 + i], values[9 + i]
        yield (
            int(year), code, region, area, sector, int(meters[i]), float(values[3 + i]),
            float(mean) if meters[i] and mean is not None else None,
            float(median) if meters[i] and median is not None else None,
        )


def build(manifest: Path, database: Path) -> dict:
    meta = json.loads(manifest.read_text())
    revision, run = meta["sha256"], meta["run_id"]
    raw = manifest.with_name(meta["file"]).read_bytes()
    if hashlib.sha256(raw).hexdigest() != revision:
        raise ValueError("snapshot checksum mismatch")
    reader = csv.reader(io.StringIO(raw.decode(meta["encoding"]), newline=""), strict=True)
    if tuple(next(reader, [])) != HEADER:
        raise ValueError("unexpected header")
    rows = list(reader)
    if not rows or len(rows) != meta["rows"] or any(len(r) != len(HEADER) for r in rows):
        raise ValueError("source shape mismatch")
    keys = Counter((r[0].strip(), r[1].strip()) for r in rows)
    with closing(sqlite3.connect(database)) as db, db:
        db.executescript(DDL)
        db.execute("BEGIN IMMEDIATE")
        existing = db.execute(
            "SELECT status,rejected FROM runs WHERE revision=?", (revision,)
        ).fetchone()
        if existing:
            return dict(status=existing[0], rejected=existing[1], reused=True)
        rejected = 0
        valid = []
        for n, row in enumerate(rows, 1):
            db.execute("INSERT INTO bronze VALUES (?,?,?)",
                       (revision, n, json.dumps(dict(zip(HEADER, row)))))
            try:
                if keys[row[0].strip(), row[1].strip()] > 1:
                    raise ValueError("duplicate year and code")
                pair = list(transform(row))
            except ValueError as exc:
                db.execute("INSERT INTO quarantine VALUES (?,?,?,?)",
                           (revision, n, run, str(exc)))
                rejected += 1
            else:
                valid.extend((revision, *record) for record in pair)
        if len(valid) != 2 * (len(rows) - rejected):
            raise ValueError("sector reconciliation failed")
        if not rejected:
            db.executemany("INSERT INTO silver VALUES (?,?,?,?,?,?,?,?,?,?)", valid)
            db.execute("""
                INSERT INTO gold
                SELECT revision,year,sector,count(*),sum(meters=0),sum(meters),
                       sum(gwh),sum(gwh)*1000000.0/nullif(sum(meters),0)
                FROM silver WHERE revision=? GROUP BY revision,year,sector
            """, (revision,))
        status = "blocked" if rejected else "passed"
        db.execute("INSERT INTO runs VALUES (?,?,?,?,?,CURRENT_TIMESTAMP)",
                   (revision, run, status, len(rows), rejected))
        return dict(status=status, rejected=rejected, reused=False)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--database", type=Path, default=Path("data/lake.sqlite"))
    args = parser.parse_args()
    result = build(args.manifest, args.database)
    print(json.dumps(result))
    if result["status"] != "passed":
        raise SystemExit(1)
