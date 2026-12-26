# Reproduction and operations

## Run locally

From the repository root with Python 3.11+ (tested on Linux 3.13.5), use an isolated environment. The offline path needs only the standard library.

```bash
python3 -m venv .venv
source .venv/bin/activate
export PYTHONPATH=src
python -m unittest discover -s tests -v
python -m gasinsight.ingestion.desnz tests/fixtures/sample.csv
```

With package access, install the package and run the same suite under Pytest.

```bash
python -m pip install -e '.[dev]'
python -m pytest -q
ruff check src tests
```

## Stage the pinned December 2026 release

Run `python -m gasinsight.ingestion.desnz` with network access. For manual import, save the [original CSV](https://assets.publishing.service.gov.uk/media/6b216830e5a4867a05ed26a9/gas_LA_stacked_2005-2025.csv) unedited as ~/Downloads/gas_LA_stacked_2005-2025.csv, then run

```bash
mkdir -p data/incoming
cp -n ~/Downloads/gas_LA_stacked_2005-2025.csv data/incoming/
python -m gasinsight.ingestion.desnz data/incoming/gas_LA_stacked_2005-2025.csv
```

Record actual download time separately for manual files. Local imports allow partial samples. Verify all 21 years and compare counts before promotion. Automatic download checks year presence but cannot detect every truncation. Review duplicates, missingness, zero meters and unparsed measures in the JSON. Each successful run adds a manifest under ignored data/landing. Equal bytes reuse the CSV. Changed bytes get a new SHA-256 path. Use one writer locally. A failed write can leave a partial file, so investigate integrity errors before retrying.

## Local Bronze, Silver and Gold

Use the run_id printed by the ingestion command above. Replace RUN_ID with that value.

```bash
python -m gasinsight.lake data/landing/RUN_ID.json
```

Use a manifest generated after encoding detection was added. For an older manifest, rerun ingestion first. The ignored data/lake.sqlite stores each source hash once. Use --database data/rebuild.sqlite to test changed transformation logic on a fresh database. See [table contracts](data_dictionary.md). The local runner accepts partial fixture releases, so select the verified hash from the [source register](source_register.md) for analysis.

## Rebuild the local analytics

Use the original gas release for this step. Stage the ONS and EPC inputs using the sections below before running geography and EPC analysis. The ONS services can return different bytes for the same logical release. If a pinned hash changes, review the new snapshot and coverage before deliberately upgrading the pins. Never relabel a new file with an old hash.

```bash
python -m pip install -e '.[ml]'
python -m gasinsight.analysis
python -m gasinsight.backtest
python -m gasinsight.review
python -m gasinsight.epc_analysis
python -m gasinsight.geography
python scripts/check_dashboard.py
```

## Connect from a networked terminal

Run `bash scripts/connect.sh github` to create or verify a private gasinsight-uk repository under your signed-in personal GitHub account and configure origin. Check the selected account first with gh auth status. No push is included. After an approved push to main, GitHub Actions runs Ruff, Pytest and a wheel build. Check your included Actions allowance before enabling runs.

Install the [Databricks CLI](https://docs.databricks.com/aws/en/dev-tools/cli/install) and run `bash scripts/connect.sh databricks` to sign in via browser, save the local gasinsight-dev profile and validate the dev bundle. Use a dedicated profile name. Keep authentication files outside Git. Validation does not deploy or run the job. The bundle defines five development jobs. The original workspace was deployed manually. For another workspace, review the host in databricks.yml and scripts/connect.sh, the workspace catalog, schema names, privileges and serverless dependencies before running any deployment command.

## Development Delta job

After approval to write to workspace, run `bash scripts/run_dev.sh` from the Linux project terminal with the authenticated gasinsight-dev profile. Requires the pinned local CSV, serverless jobs, schema creation on workspace, and managed Volume and table permissions. Stop on permission errors and review grants. No grants are changed by the script.

The script validates and deploys the bundle, creates workspace.gasinsight_dev_{ops,bronze,silver,gold} and the ops landing Volume if absent, uploads the verified CSV without overwrite and runs annual_batch. It leaves workspace.default untouched. The CSV is small enough for driver parsing. Spark writes Delta tables and computes annual Gold values. Successful reruns append one ops.ingestion_manifest entry per run and insert missing data keys only. Tables commit separately. Check the successful run and manifest before using results. Changes to transformation logic on a previously loaded revision require a separate migration. No schedule is enabled.

To repeat just the batch use `databricks bundle run -t dev -p gasinsight-dev annual_batch`. Verify 7,773 bronze.gas_raw, 15,546 silver.gas_area_year and 42 gold.gas_year_sector records for the pinned hash after both runs. These layer names refer to the development schemas above.

## Check ONS geography

Run `PYTHONPATH=src .venv/bin/python -m gasinsight.ingestion.ons` with network access and the pinned gas snapshot. Review data/ons under the printed hash and timestamp. The script withholds the joined 2025 lookup on unmatched codes. Repeated code sets do not prove historical boundary equivalence. No polygons or workspace writes are involved.

## Local panel and map inputs

With the pinned gas and ONS snapshots present, run `PYTHONPATH=src .venv/bin/python -m gasinsight.features` to generate the ignored data/panel-*.csv. Run `PYTHONPATH=src .venv/bin/python -m gasinsight.ingestion.boundaries` online for simplified WGS84 GeoJSON. The downloader checks code coverage and polygon presence, without topology validation. Use only for 2025 display. Keep ONS attribution from the source register on the map.

## 2025 map data

Run `PYTHONPATH=src .venv/bin/python -m gasinsight.geography` with pinned local inputs and SQLite Silver/Gold to produce data/gas_2025.geojson. Null ratios mean no meters. Keep the embedded attribution visible on maps.

After approval, `bash scripts/geography_dev.sh` validates local inputs, deploys the development bundle, stages both ONS files and runs geography_2025. The job requires the previous annual batch. Join workspace.gasinsight_dev_gold.district_sector_2025 to workspace.gasinsight_dev_silver.district_2025 on code and geometry_revision = revision. Filter to one sector when drawing a map.

See [regional analysis and benchmark reproduction](regional_analysis.md) for the local 2015–2025 panel.

[Aggregate EPC association analysis](epc_analysis.md) covers England and Wales and includes reproduction commands.

## Forest comparison and change review

After the local Silver build, install with `python -m pip install -e '.[ml]'` in a Python 3.11–3.13 environment, then run `python -m gasinsight.review`. See [model card](model_card.md). Outputs under data include forest_metrics.csv, forest_predictions.csv, change_review.csv and review_sensitivity.csv.

## Development analytics job

After approval run `bash scripts/analytics_dev.sh` in the authenticated desktop terminal. Requires the deployed annual Silver data, pinned local EPC workbook, MLflow experiment permissions, notebook package access and a serverless environment compatible with scikit-learn 1.7.1. The script deploys the bundle, stages the aggregate ODS and starts analytics_dev. No schedule or model registration. The experiment is under the running user's workspace home as gasinsight-dev.

See [analytics tables](data_dictionary.md). A new run retains its own history. To investigate failures, inspect the notebook logs and MLflow run before retrying. Check ops.analytics_completed before using outputs. A failed attempt can leave unreferenced history rows. No cleanup runs automatically.

[Databricks AI/BI dashboard draft and acceptance checks](../dashboards/README.md)


## Failure and recovery

1. Inspect the failed task and identify the release hash and batch. Stop on checksum, schema, coverage or reconciliation errors. Check the Jobs history for failures because the success manifest cannot report them.
2. For a transient failure, retry the affected job against the same pinned inputs. Compare the counts and run IDs using [rerun SQL](../sql/verify_rerun.sql). MERGE inserts missing keys. An existing incorrect value requires a reviewed migration.
3. Run [analytics verification](../sql/verify_analytics.sql) before dashboard sign-off. Expect seven PASS rows and one common run ID. Compare the latest completed batch to MLflow and check the dashboard filters manually.
4. For code rollback, use a separate clean checkout at a known-good commit. Review the bundle diff and validate before authorised deployment. Code rollback does not restore Delta data. Preserve prior batches, investigate the bad release and rerun approved analysis. Avoid deleting history.
