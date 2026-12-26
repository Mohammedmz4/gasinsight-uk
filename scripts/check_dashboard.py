"""Exercise dashboard SQL on local measures, with synthetic operations metadata."""

import csv
import json
import sqlite3
from pathlib import Path

from gasinsight.dashboard import GOLD_SCHEMA, OPS_SCHEMA, GEO, REV

db = sqlite3.connect(":memory:")


def load(name, filename, numeric):
    with Path("data", filename + ".csv").open() as file:
        reader = csv.DictReader(file)
        fields = reader.fieldnames
        db.execute(f"CREATE TABLE {name} ({','.join(fields)})")
        for row in reader:
            values = [float(v) if v and k in numeric.split() else
                      int(v == "True") if v in ("True", "False") else v or None
                      for k, v in row.items()]
            db.execute(f"INSERT INTO {name} VALUES ({','.join('?' for _ in fields)})", values)


load("regional_trends", "regions", "year meters gwh kwh_per_meter")
load("epc_districts", "epc_join", "score kwh meters")
load("epc_estimates", "epc_results", "slope low high n")
load("change_review", "change_review", "year change_pct median_pct prior_meters meters")
load("model_metrics", "forest_metrics", "n mae rmse weighted_mae weighted_rmse")
load("regression", "release_backtest", "n mae rmse weighted_mae weighted_rmse")
db.executescript("""
INSERT INTO model_metrics SELECT sector,year,method,n,mae,rmse,weighted_mae,weighted_rmse
FROM regression WHERE method='ols';
CREATE TABLE analytics_completed AS SELECT 1 AS completed_at, 'example' AS batch_revision;
CREATE TABLE ingestion_manifest AS SELECT 1 AS completed_at, 7773 AS source_rows,
'example' AS run_id, 'example' AS revision;
CREATE TABLE district_sector_2025(code,district,sector,meters,gwh,kwh_per_meter,
revision,geometry_revision);
""")
for feature in json.loads(Path("data/gas_2025.geojson").read_text())["features"]:
    p = feature["properties"]
    for sector in ("domestic", "non_domestic"):
        db.execute("INSERT INTO district_sector_2025 VALUES (?,?,?,?,?,?,?,?)", (
            p["LAD25CD"], p["LAD25NM"], sector, p[sector+"_meters"],
            p[sector+"_gwh"], p[sector+"_kwh_per_meter"], REV, GEO))

draft = json.loads(Path("dashboards/gasinsight.lvdash.json").read_text())
expected = dict(regions=24, annual=22, headline=1, places=700, ratings=317, estimates=4, models=24,
                alerts=6, loads=1, runs=1)
columns = {}
for dataset in draft["datasets"]:
    name = dataset["name"]
    sql = "".join(dataset["queryLines"]).replace(GOLD_SCHEMA, "").replace(OPS_SCHEMA, "")
    result = db.execute(sql)
    columns[name] = {d[0] for d in result.description}
    rows = result.fetchall()
    assert len(rows) == expected[name], name
    if name == "places":
        assert len({(r[0], r[1]) for r in rows}) == 700
    print(name, len(rows))
for page in draft["pages"]:
    for item in page["layout"]:
        query = item["widget"]["queries"][0]["query"]
        assert all(f["name"] in columns[query["datasetName"]] for f in query["fields"])
assert columns.keys() == expected.keys()
