"""Join December 2025 display polygons to the pinned 2025 Silver slice."""

import hashlib
import json
import math
import sqlite3
from collections import Counter
from contextlib import closing
from pathlib import Path

from gasinsight.delta import REV, ROOT, SILVER, publish
from gasinsight.features import ONS, districts
from gasinsight.ingestion.boundaries import check

GEO = "853c1be27b61ad83ef2ea7a479a15d8ae6c3e0baec98818833cebe0c74a8b237"
VOLUME = Path("/Volumes/workspace/gasinsight_dev_ops/landing")
SECTORS = ("domestic", "non_domestic")


def polygons(raw, names):
    if hashlib.sha256(raw).hexdigest() != GEO:
        raise ValueError("Boundary checksum mismatch")
    data = json.loads(raw)
    check(data, names)
    if data["crs"]["properties"]["name"] != "EPSG:4326":
        raise ValueError("Unexpected coordinate system")
    for feature in data["features"]:
        props = feature["properties"]
        if props["LAD25NM"] != names[props["LAD25CD"]]:
            raise ValueError("ONS labels disagree")
        geometry = feature["geometry"]
        parts = geometry["coordinates"]
        if geometry["type"] == "Polygon":
            parts = [parts]
        for part in parts:
            if not part:
                raise ValueError("Empty polygon")
            for ring in part:
                if len(ring) < 4 or ring[0] != ring[-1]:
                    raise ValueError("Incomplete ring")
                if any(not (-10 <= x <= 3 and 49 <= y <= 62) for x, y in ring):
                    raise ValueError("Coordinates outside GB bounds")
    return data


def metrics(rows, codes):
    result = {}
    for code, sector, meters, gwh in rows:
        key = code, sector
        if key in result or meters < 0 or not math.isfinite(gwh) or gwh < 0:
            raise ValueError(f"Invalid or duplicate measure {key}")
        result[key] = (meters, gwh, gwh * 1e6 / meters if meters else None)
    if result.keys() != {(c, s) for c in codes for s in SECTORS}:
        raise ValueError("Expected both sectors for every district")
    return result


def local():
    names = districts()
    path = next((Path("data/boundaries") / GEO).glob("*/districts.geojson"))
    data = polygons(path.read_bytes(), names)
    with closing(sqlite3.connect("file:data/lake.sqlite?mode=ro", uri=True)) as db:
        measures = metrics(db.execute(
            "SELECT code,sector,meters,gwh FROM silver WHERE revision=? AND year=2025",
            (REV,)), names)
        for sector in SECTORS:
            m, g = db.execute(
                "SELECT meters,gwh FROM gold WHERE revision=? AND year=2025 AND sector=?",
                (REV, sector)).fetchone()
            values = [measures[c, sector] for c in names]
            if sum(x[0] for x in values) != m or not math.isclose(
                math.fsum(x[1] for x in values), g, rel_tol=1e-12
            ):
                raise ValueError("Gold mismatch")
            print(sector, m, g, "null ratios", sum(x[2] is None for x in values))
    for feature in data["features"]:
        props = feature["properties"]
        for sector in SECTORS:
            for key, value in zip(("meters", "gwh", "kwh_per_meter"),
                                  measures[props["LAD25CD"], sector]):
                props[f"{sector}_{key}"] = value
    data["revisions"] = dict(gas=REV, boundaries=GEO, names=ONS)
    data["attribution"] = ("DESNZ and Office for National Statistics, OGL v3.0. "
                           "Contains OS data © Crown copyright and database right 2025.")
    output = Path("data/gas_2025.geojson")
    output.write_text(json.dumps(data, allow_nan=False, separators=(",", ":")))
    print(output, Counter(f["geometry"]["type"] for f in data["features"]))


def run(spark):
    from gasinsight.ingestion.ons import lookup

    raw = (VOLUME / f"{ONS}.json").read_bytes()
    if hashlib.sha256(raw).hexdigest() != ONS:
        raise ValueError("ONS checksum mismatch")
    names = lookup(json.loads(raw))
    data = polygons((VOLUME / f"{GEO}.geojson").read_bytes(), names)
    rows = [(GEO, f["properties"]["LAD25CD"], f["properties"]["LAD25NM"],
             "2025-12", json.dumps(f["geometry"], separators=(",", ":")))
            for f in data["features"]]
    frame = spark.createDataFrame(rows, "revision STRING, code STRING, district STRING, "
                                  "vintage STRING, geometry_json STRING")
    table = ROOT + "silver.district_2025"
    publish(spark, frame, table, "revision code", 350)
    source = f"SELECT code,sector,meters,gwh FROM {SILVER} WHERE gas_year=2025 AND revision='{REV}'"
    before = metrics(spark.sql(source).collect(), names)
    joined = spark.sql(f"""
        SELECT s.revision,s.gas_year,s.code,s.sector,s.meters,s.gwh,
               try_divide(s.gwh*1000000.0,s.meters) AS kwh_per_meter,
               d.revision AS geometry_revision,d.district
        FROM {SILVER} s JOIN {table} d ON s.code=d.code
        WHERE s.gas_year=2025 AND s.revision='{REV}' AND d.revision='{GEO}'
    """)
    if metrics(joined.select("code", "sector", "meters", "gwh").collect(), names) != before:
        raise ValueError("Join changed Silver measures")
    publish(spark, joined, ROOT + "gold.district_sector_2025",
            "revision geometry_revision code sector", 700)


if __name__ == "__main__":
    local()
