"""Generate a draft Lakeview dashboard from versioned SQL and ONS geometry."""

import json
from pathlib import Path

from gasinsight.features import districts
from gasinsight.geography import GEO, REV, polygons

GOLD_SCHEMA = "workspace.gasinsight_dev_gold."
OPS_SCHEMA = "workspace.gasinsight_dev_ops."


def point(geometry):
    """Midpoint of the widest interior span sampled on the largest polygon."""
    parts = geometry["coordinates"]
    if geometry["type"] == "Polygon":
        parts = [parts]

    def area(part):
        ring = part[0]
        return abs(sum(x*b-a*y for (x, y), (a, b) in zip(ring, ring[1:])))

    part = max(parts, key=area)
    ys = [p[1] for p in part[0]]
    low, high = min(ys), max(ys)
    spans = []
    for i in range(1, 16):
        lat = low + (high-low)*i/16
        xs = sorted(x+(lat-y)*(a-x)/(b-y) for ring in part
                    for (x, y), (a, b) in zip(ring, ring[1:]) if (y > lat) != (b > lat))
        spans.extend((b-a, (a+b)/2, lat) for a, b in zip(xs[::2], xs[1::2]) if a < b)
    _, lon, lat = max(spans)
    return lon, lat


def build(features):
    datasets, pages = [], []

    def page(name, title):
        pages.append(dict(name=name, displayName=title, pageType="PAGE_TYPE_CANVAS", layout=[]))

    def data(name, sql):
        datasets.append(dict(name=name, displayName=name.replace("_", " ").title(),
                             catalog="workspace", schema="gasinsight_dev_gold",
                             queryLines=[sql.strip()]))

    def widget(name, kind, title, fields, pos, desc="", default=None):
        cols = fields.split()
        refs = [dict(fieldName=c, displayName=c.replace("_", " ").title()) for c in cols]
        enc = {}
        if kind == "counter":
            enc["value"] = refs[0]
        elif kind == "table":
            enc["columns"] = [dict(fieldName=r["fieldName"], title=r["displayName"]) for r in refs]
        elif kind == "filter-single-select":
            enc["fields"] = [dict(**refs[0], queryName="main_query")]
        elif kind == "symbol-map":
            enc = dict(coordinates=dict(latitude=refs[0], longitude=refs[1]),
                       size=dict(**refs[2], scale=dict(type="quantitative")),
                       color=dict(**refs[3], scale=dict(type="categorical")), extra=refs[4:])
        else:
            enc["x"] = dict(**refs[0], scale=dict(type="quantitative" if kind == "scatter"
                                                  else "categorical"))
            enc["y"] = dict(**refs[1], scale=dict(type="quantitative"))
            if len(cols) > 2:
                enc["color"] = dict(**refs[2], scale=dict(type="categorical"))
            if len(cols) > 3:
                enc["extra"] = refs[3:]
        frame = dict(title=title, showTitle=True)
        if desc:
            frame.update(showDescription=True, description=desc)
        spec = dict(widgetType=kind, version=3 if kind in ("line", "bar", "scatter") else 2,
                    frame=frame, encodings=enc)
        if default:
            spec.update(disallowAll=True, selection={"defaultSelection": {
                "values": {"dataType": "STRING", "values": [default]}}})
        query = dict(datasetName=name, disaggregated=True,
                     fields=[dict(name=c, expression=f"`{c}`") for c in cols])
        w = dict(name=f"w{len(pages)}_{len(pages[-1]['layout'])}", spec=spec,
                 queries=[dict(name="main_query", query=query)])
        pages[-1]["layout"].append(dict(widget=w, position=dict(zip(
            ("x", "y", "width", "height"), pos))))

    page("overview", "01  Demand overview")
    data("annual", f"""
        WITH totals AS (SELECT year, sector, SUM(gwh) AS gas, SUM(meters) AS meters
        FROM {GOLD_SCHEMA}regional_trends GROUP BY year, sector)
        SELECT CAST(year AS STRING) AS gas_year, sector, ROUND(gas/1000,2) AS twh,
        meters, ROUND(gas*1000000/meters,0) AS kwh_per_meter,
        ROUND(100*(gas/LAG(gas) OVER(PARTITION BY sector ORDER BY year)-1),2) AS yoy_pct
        FROM totals ORDER BY year, sector""")
    data("headline", f"""SELECT ROUND(SUM(gwh)/1000,2) AS twh, SUM(meters) AS meters,
        ROUND(SUM(gwh)*1000000/SUM(meters),0) AS kwh_per_meter
        FROM {GOLD_SCHEMA}regional_trends WHERE year=2025 AND sector='domestic'""")
    for i, (col, label) in enumerate([("twh", "Domestic TWh"), ("meters", "Domestic meters"),
                                     ("kwh_per_meter", "Domestic kWh per meter")]):
        widget("headline", "counter", label+" · 2025", col, (2*i, 0, 2, 3))
    widget("annual", "line", "Weather-corrected gas use across Great Britain",
           "gas_year twh sector", (0, 3, 6, 6),
           "DESNZ gas years 2015–2025. Domestic volume fell 7.2% while meter counts grew 7.2%.")
    widget("annual", "filter-single-select", "Gas year · trend and table", "gas_year", (0, 9, 6, 2))
    widget("annual", "table", "Annual totals and change in volume",
           "gas_year sector twh yoy_pct meters kwh_per_meter", (0, 11, 6, 6))

    data("regions", f"""SELECT region, sector,
        ROUND(100*(MAX(CASE WHEN year=2025 THEN kwh_per_meter END) /
        MAX(CASE WHEN year=2015 THEN kwh_per_meter END)-1),2) AS change_pct
        FROM {GOLD_SCHEMA}regional_trends WHERE year IN (2015,2025)
        GROUP BY region,sector ORDER BY region""")
    widget("regions", "filter-single-select", "Regional comparison · sector", "sector",
           (0, 17, 6, 2), default="domestic")
    widget("regions", "bar", "Regional change in kWh per meter · 2015 to 2025",
           "region change_pct", (0, 19, 6, 7),
           "Domestic use per meter fell in all 12 regions. Select non_domestic to compare.")

    page("places", "02  Districts")
    pts = []
    for f in features:
        lon, lat = point(f["geometry"])
        pts.append(f"('{f['properties']['LAD25CD']}',{lon:.6f},{lat:.6f})")
    data("places", f"""WITH points(code,lon,lat) AS (VALUES {','.join(pts)})
        SELECT d.district,d.sector,CAST(p.lat AS DOUBLE) AS latitude,
        CAST(p.lon AS DOUBLE) AS longitude,d.meters,ROUND(d.gwh,2) AS gwh,
        ROUND(d.kwh_per_meter,0) AS kwh_per_meter,
        CASE WHEN d.meters=0 THEN 'No meters' ELSE 'Reported' END AS coverage
        FROM {GOLD_SCHEMA}district_sector_2025 d JOIN points p ON d.code=p.code
        WHERE d.revision='{REV}' AND d.geometry_revision='{GEO}'""")
    widget("places", "filter-single-select", "Sector · 2025", "sector", (0, 0, 3, 2), default="domestic")
    widget("places", "filter-single-select", "District", "district", (3, 0, 3, 2))
    widget("places", "symbol-map", "Consumption per meter · 2025",
           "latitude longitude kwh_per_meter coverage district meters gwh", (0, 2, 6, 9),
           "Larger marks indicate higher kWh per meter. One point per district. ONS OGL v3.0. "
           "Contains OS data © Crown copyright and database right 2025.")
    widget("places", "table", "District detail · blank ratios indicate zero meters",
           "district sector meters gwh kwh_per_meter coverage", (0, 11, 6, 6))

    page("epc", "03  Energy efficiency")
    data("ratings", f"""SELECT e.score, ROUND(e.kwh,1) AS kwh_per_meter,e.region,
        d.district,e.meters FROM {GOLD_SCHEMA}epc_districts e JOIN {GOLD_SCHEMA}district_sector_2025 d
        ON e.code=d.code AND e.gas_revision=d.revision WHERE d.sector='domestic'
        AND d.geometry_revision='{GEO}' AND e.kwh IS NOT NULL""")
    data("estimates", f"""SELECT regional,weighted,n,ROUND(slope,1) AS slope,
        ROUND(low,1) AS lower_95,ROUND(high,1) AS upper_95 FROM {GOLD_SCHEMA}epc_estimates""")
    widget("ratings", "filter-single-select", "Region · scatter only", "region", (0, 0, 6, 2))
    widget("ratings", "scatter", "Median EPC score and domestic gas use",
           "score kwh_per_meter region district meters", (0, 2, 6, 8),
           "317 districts in England and Wales. MHCLG 2016–26 certificate sample and DESNZ 2025. "
           "An association cannot establish household savings.")
    widget("estimates", "table", "Change in kWh per meter per EPC point · all districts",
           "regional weighted n slope lower_95 upper_95", (0, 10, 6, 5),
           "Regional adjusts for region. Weighted uses meter counts. Approximate HC1 intervals.")

    page("models", "04  Forecast evaluation")
    data("models", f"""SELECT sector,fold,method,n,ROUND(mae,1) AS mae,ROUND(rmse,1) AS rmse,
        ROUND(weighted_mae,1) AS weighted_mae,ROUND(weighted_rmse,1) AS weighted_rmse
        FROM {GOLD_SCHEMA}model_metrics""")
    widget("models", "filter-single-select", "Sector", "sector", (0, 0, 3, 2), default="domestic")
    widget("models", "filter-single-select", "Evaluation period", "fold", (3, 0, 3, 2), default="pooled")
    widget("models", "bar", "Mean absolute error · lower is better", "method mae", (0, 2, 6, 6),
           "kWh per meter. Carry-forward had the lowest pooled error in both sectors. "
           "2021–23 development folds use a two-year lag and revised data.")
    widget("models", "table", "District errors and meter-weighted sensitivity",
           "method n mae rmse weighted_mae weighted_rmse", (0, 8, 6, 5))

    page("review", "05  Review and refresh")
    data("alerts", f"""SELECT year,sector,area,ROUND(change_pct,2) AS change_pct,
        ROUND(median_pct,2) AS sector_median_pct,prior_meters,meters
        FROM {GOLD_SCHEMA}change_review WHERE flagged ORDER BY year DESC,sector,area""")
    data("loads", f"""SELECT completed_at,source_rows,run_id,revision
        FROM {OPS_SCHEMA}ingestion_manifest ORDER BY completed_at DESC LIMIT 10""")
    data("runs", f"""SELECT completed_at,batch_revision FROM {OPS_SCHEMA}analytics_completed
        ORDER BY completed_at DESC LIMIT 5""")
    widget("alerts", "table", "Unusual changes in gas use per meter",
           "year sector area change_pct sector_median_pct prior_meters meters", (0, 0, 6, 7),
           "2024–25 changes beyond the 2021–23 sector threshold. Check meter counts and customer mix. "
           "These flags do not identify faults.")
    widget("runs", "table", "Completed analyses · MLflow run IDs",
           "completed_at batch_revision", (0, 7, 6, 4))
    widget("loads", "table", "Successful gas loads · annual source",
           "completed_at source_rows run_id revision", (0, 11, 6, 5),
           "For failed attempts, inspect Databricks Jobs. Only completed loads appear here.")
    return dict(datasets=datasets, pages=pages)


if __name__ == "__main__":
    raw = next((Path("data/boundaries") / GEO).glob("*/districts.geojson")).read_bytes()
    output = build(polygons(raw, districts())["features"])
    Path("dashboards/gasinsight.lvdash.json").write_text(json.dumps(output, indent=2)+"\n")
