"""Pinned GB release. Parse the small CSV on the driver and aggregate with Spark."""

import csv
import hashlib
import io
import json
from collections import Counter
from pathlib import Path
from uuid import uuid4

from gasinsight.ingestion.desnz import HEADER, YEARS, URL
from gasinsight.lake import transform

REV = "f18d355ac9b5d9e991a0cadd588fd28130cb6fab3a2faf9b387bb2e59d1e21fd"
ROOT = "workspace.gasinsight_dev_"
FILE = Path("/Volumes/workspace/gasinsight_dev_ops/landing") / f"{REV}.csv"
SILVER = ROOT + "silver.gas_area_year"
GOLD = ROOT + "gold.gas_year_sector"


def parse(raw):
    if hashlib.sha256(raw).hexdigest() != REV:
        raise ValueError("Unexpected release checksum")
    reader = csv.reader(io.StringIO(raw.decode("cp1252"), newline=""), strict=True)
    if tuple(next(reader, [])) != HEADER:
        raise ValueError("Unexpected header")
    rows = list(reader)
    if len(rows) != 7773 or {r[0] for r in rows} != YEARS:
        raise ValueError("Incomplete release")
    return rows


def classify(rows):
    keys = Counter((r[0].strip(), r[1].strip()) for r in rows)
    valid, rejected = [], []
    for n, row in enumerate(rows, 1):
        try:
            if keys[row[0].strip(), row[1].strip()] != 1:
                raise ValueError("duplicate area-year")
            pair = list(transform(row))
        except ValueError as exc:
            rejected.append((REV, n, str(exc)))
        else:
            valid.extend((REV, *record) for record in pair)
    return valid, rejected


def publish(spark, frame, table, keys, expected):
    # A single job writer inserts missing keys only. Never update older snapshots.
    frame.createOrReplaceTempView("gi_incoming")
    spark.sql(f"CREATE TABLE IF NOT EXISTS {table} USING DELTA AS "
              "SELECT * FROM gi_incoming WHERE false")
    match = " AND ".join(f"t.{key}=s.{key}" for key in keys.split())
    spark.sql(f"MERGE INTO {table} t USING gi_incoming s ON {match} "
              "WHEN NOT MATCHED THEN INSERT *")
    # Scope to the incoming snapshot, including both revisions for joined facts.
    versions = [k for k in keys.split() if k == "revision" or k.endswith("_revision")]
    columns = ", ".join(versions)
    count = spark.sql(
        f"SELECT count(*) FROM {table} JOIN "
        f"(SELECT DISTINCT {columns} FROM gi_incoming) incoming_versions "
        f"USING ({columns})"
    ).first()[0]
    if count != expected:
        raise ValueError(f"{table} has {count} rows, expected {expected}")


def run(spark):
    rows = parse(FILE.read_bytes())
    run_id = uuid4().hex
    bronze = spark.createDataFrame(
        [(REV, n, json.dumps(dict(zip(HEADER, row)))) for n, row in enumerate(rows, 1)],
        "revision STRING, record_id BIGINT, raw_json STRING",
    )
    publish(spark, bronze, ROOT + "bronze.gas_raw", "revision record_id", len(rows))
    stored = spark.sql(f"SELECT raw_json FROM {ROOT}bronze.gas_raw "
                       f"WHERE revision='{REV}' ORDER BY record_id").collect()
    decoded = [json.loads(r[0]) for r in stored]
    if [[r[k] for k in HEADER] for r in decoded] != rows:
        raise ValueError("Bronze differs from source")
    valid, rejected = classify(rows)
    if rejected:
        bad = spark.createDataFrame(rejected, "revision STRING, record_id BIGINT, reason STRING")
        publish(spark, bad, ROOT + "ops.quarantine", "revision record_id", len(rejected))
        raise ValueError(f"Blocked {len(rejected)} records. Check ops.quarantine")
    silver = spark.createDataFrame(
        valid, "revision STRING, gas_year INT, code STRING, region STRING, area STRING, "
        "sector STRING, meters BIGINT, gwh DOUBLE, mean_kwh DOUBLE, median_kwh DOUBLE",
    )
    publish(spark, silver, SILVER, "revision gas_year code sector", 15546)
    gold = spark.sql(f"""
        SELECT revision, gas_year, sector, count(*) AS areas,
               sum(CASE WHEN meters=0 THEN 1 ELSE 0 END) AS zero_meter_areas,
               sum(meters) AS meters, sum(gwh) AS gwh,
               sum(gwh)*1000000.0/nullif(sum(meters),0) AS kwh_per_meter
        FROM {SILVER} WHERE revision='{REV}'
        GROUP BY revision, gas_year, sector
    """)
    publish(spark, gold, GOLD, "revision gas_year sector", 42)
    spark.sql(f"""
        CREATE TABLE IF NOT EXISTS {ROOT}ops.ingestion_manifest (
          run_id STRING, revision STRING, source_url STRING, source_rows BIGINT,
          completed_at TIMESTAMP
        ) USING DELTA
    """)
    spark.sql(f"INSERT INTO {ROOT}ops.ingestion_manifest "
              f"SELECT '{run_id}', '{REV}', '{URL}', {len(rows)}, current_timestamp()")
    spark.sql(f"SELECT * FROM {GOLD} WHERE revision='{REV}' AND gas_year=2025").show()
    return run_id
