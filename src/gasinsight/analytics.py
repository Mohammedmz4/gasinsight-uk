"""Small-panel driver analysis with versioned Delta outputs and MLflow tracking."""

import math
from collections import defaultdict
from pathlib import Path

from gasinsight.analysis import describe
from gasinsight.backtest import evaluate
from gasinsight.delta import REV, ROOT, SILVER, publish
from gasinsight.epc_analysis import estimate, join
from gasinsight.ingestion.epc import SHA, decode
from gasinsight.review import calculate

TABLES = {
    "regional_trends": ("year sector region", 264),
    "model_metrics": ("sector fold method", 24),
    "model_predictions": ("sector year code", 2082),
    "change_review": ("sector year code", 1388),
    "threshold_sensitivity": ("sector year quantile", 12),
    "epc_districts": ("code", 318),
    "epc_estimates": ("regional weighted", 4),
}


def validate(tables):
    for name, (key, count) in TABLES.items():
        rows = tables[name]
        keys = {tuple(row[k] for k in key.split()) for row in rows}
        if len(rows) != count or len(keys) != count or any(None in k for k in keys):
            raise ValueError(f"Invalid count or key in {name}")
        if any(isinstance(v, float) and not math.isfinite(v) for r in rows for v in r.values()):
            raise ValueError(f"Nonfinite value in {name}")


def build(rows, epc):
    groups = defaultdict(list)
    for sector, code, year, meters, gwh, area, region in rows:
        groups[year, sector, region].append((meters, gwh))
    regional = [dict(year=y, sector=s, region=r, **describe(values))
                for (y, s, r), values in sorted(groups.items())]
    joined = join([(c, r, m, g) for s, c, y, m, g, _, r in rows
                   if s == "domestic" and y == 2025 and c.startswith(("E", "W"))], epc)
    estimates = [estimate(joined, a, w) for a in (False, True) for w in (False, True)]
    metrics, preds, reviews, sensitivity = calculate([tuple(r[:6]) for r in rows])
    for row in metrics:
        row["fold"] = str(row["fold"])
    for row in evaluate([(y, s, c, m, g) for s, c, y, m, g, _, _ in rows if y <= 2023]):
        if row["method"] == "ols":
            row["fold"] = str(row.pop("year"))
            del row["latest"], row["training_pairs"]
            metrics.append(row)
    tables = dict(regional_trends=regional, model_metrics=metrics, model_predictions=preds,
                  change_review=reviews, threshold_sensitivity=sensitivity,
                  epc_districts=joined, epc_estimates=estimates)
    validate(tables)
    return tables


def track(client, tables, commit, version):
    client.log_params(dict(gas_revision=REV, epc_revision=SHA, git_commit=commit,
                           sklearn=version, development_years="2021-2023", horizon=2,
                           forest_trees=150, max_depth=5, min_samples_leaf=30, seed=42,
                           forest_inputs="log_kwh_per_meter,log_meters", threshold_quantile=0.99))
    for row in tables["model_metrics"]:
        prefix = f"{row['sector']}.{row['method']}.{row['fold']}"
        client.log_metrics({f"{prefix}.{k}": row[k] for k in
                            ("mae", "rmse", "weighted_mae", "weighted_rmse", "n")})
    client.log_metric("review_flags", sum(r["flagged"] for r in tables["change_review"]))


def run(spark, commit):
    import mlflow
    import sklearn

    if sklearn.__version__ != "1.7.1":
        raise ValueError("Expected scikit-learn 1.7.1")
    epc = decode(Path(f"/Volumes/workspace/gasinsight_dev_ops/landing/{SHA}.ods").read_bytes())
    rows = spark.sql(f"""
        SELECT sector,code,gas_year,meters,gwh,area,region FROM {SILVER}
        WHERE revision='{REV}' AND gas_year BETWEEN 2015 AND 2025
        ORDER BY sector,code,gas_year
    """).take(7701)
    if len(rows) != 7700:
        raise ValueError("Unexpected Silver coverage")
    user = spark.sql("SELECT current_user()").first()[0]
    mlflow.set_experiment(f"/Users/{user}/gasinsight-dev")
    with mlflow.start_run(run_name="annual-development") as active:
        batch = active.info.run_id
        tables = build(rows, epc)
        track(mlflow, tables, commit, sklearn.__version__)
        for name, (key, count) in TABLES.items():
            frame = spark.createDataFrame([dict(r, revision=REV, batch_revision=batch)
                                           for r in tables[name]])
            publish(spark, frame, ROOT + "gold.history_" + name,
                    "batch_revision " + key, count)
    manifest = ROOT + "ops.analytics_completed"
    spark.sql(f"CREATE TABLE IF NOT EXISTS {manifest} "
              "(batch_revision STRING, completed_at TIMESTAMP) USING DELTA")
    for name in TABLES:
        spark.sql(f"""CREATE OR REPLACE VIEW {ROOT}gold.{name} AS
            SELECT * FROM {ROOT}gold.history_{name} WHERE batch_revision IN
            (SELECT batch_revision FROM {manifest}
             ORDER BY completed_at DESC, batch_revision DESC LIMIT 1)""")
    spark.sql(f"INSERT INTO {manifest} SELECT '{batch}', current_timestamp()")
    print("Published analytics run", batch)
