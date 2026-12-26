# GasInsight UK

**How can gas use fall while the number of meters grows?** Between 2015 and 2025 the domestic meter count across Great Britain grew 7.23%, while weather-corrected consumption per meter fell 13.46%. Together those changes produced a 7.20% fall in domestic volume.

GasInsight UK is an independent portfolio project by Mohammed Shadab Khan. It helps a planning analyst separate changes in the number of meters from changes in usage, compare districts and investigate unusual year-on-year movements. It uses public aggregate data and has no access to customer or network asset records.

[Executive brief (PDF)](docs/executive_brief.pdf) · [Architecture](docs/architecture.md) · [Dashboard definition](dashboards/gasinsight.lvdash.json) · [Runbook](docs/runbook.md)

## What a planning analyst can learn

| Change across 350 districts, 2015–2025 | Domestic | Non-domestic |
|---|---:|---:|
| Meter count | +7.23% | −12.87% |
| Gas per meter | −13.46% | −1.91% |
| Total volume | −7.20% | −14.53% |

**Investigate the two sectors separately.** Domestic intensity declined in all 12 reported regions. Non-domestic intensity rose in four, including a 12.72% rise in the East Midlands. Check business mix and the meter base before extrapolating a national trend. [Regional results](docs/regional_analysis.md)

**Treat energy efficiency as an association.** In 317 English and Welsh districts, the unadjusted correlation between median EPC score and domestic gas per meter was weak (−0.09). Regional adjustment and meter weighting changed the estimate. The sample cannot establish retrofit savings. [Statistical analysis](docs/epc_analysis.md)

**Keep the simple benchmark.** Carrying forward the latest available intensity beat linear regression and a random forest on pooled mean absolute error in both sectors. Development folds simulate publication delays using revised records. Six of 1,388 annual changes exceeded a separate peer-based review threshold. Those flags support investigation only. [Model card](docs/model_card.md)

## How the project runs

Python validates DESNZ, ONS and MHCLG releases. Local scripts stage files in a Unity Catalog Volume. Databricks Jobs write Delta tables using PySpark and SQL. MLflow records development comparisons. Seven Gold views select the latest completed analytics batch. The private AI/BI draft contains five pages, 22 widgets and ten datasets. [Dashboard guide](dashboards/README.md)

- **Repeatability.** Two cloud ingestion runs on one checksum produced distinct audit entries and unchanged counts of 7,773 Bronze, 15,546 Silver and 42 annual Gold rows.
- **Geography.** All 350 district codes matched the 2025 ONS lookup. The map uses representative points. Historical boundary equivalence is unverified.
- **Delivery.** GitHub Actions runs Ruff, Pytest and a wheel build. Development deployment is manual. The project has no automatic retraining, production promotion or live fault alerts.

## Try it offline

From the repository root on Linux or macOS with Python 3.11–3.13, run the tests and ingest the small synthetic fixture without credentials.

```bash
python3 -m venv .venv
source .venv/bin/activate
export PYTHONPATH=src
python -m unittest discover -s tests -v
python -m gasinsight.ingestion.desnz tests/fixtures/sample.csv
```

[Source register and licences](docs/source_register.md) · [Data dictionary](docs/data_dictionary.md) · [Execution evidence](docs/implementation_log.md) · [Analytical SQL](sql/sector_trends.sql)

Contains public sector information licensed under the Open Government Licence v3.0. Geography from the Office for National Statistics. Contains OS data © Crown copyright and database right 2025.
