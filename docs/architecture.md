# GasInsight UK architecture

The arrows show data dependencies. A developer runs the jobs in sequence. The bundle does not schedule an automatic workflow.

```mermaid
flowchart TB
  gas["DESNZ annual gas CSV"] --> land
  ons["ONS codes and district polygons"] --> land
  epc["MHCLG aggregate EPC workbook"] --> land
  land["Local checksum checks and manual upload to Unity Catalog Volume"]
  land --> batch["annual_batch"]
  batch --> bronze["Bronze • original fields"]
  bronze --> gate{"Keys, units and totals valid?"}
  gate -->|No| stop["Quarantine invalid records and stop"]
  gate -->|Yes| silver["Silver • area, gas year and sector"]
  silver --> yearly["Gold • annual totals"]
  land --> geo["geography_2025"]
  silver --> geo
  geo --> map["Silver geometry and Gold district measures"]
  land --> analysis["analytics_dev"]
  silver --> analysis
  analysis --> ml["MLflow • parameters, revisions and errors"]
  analysis --> history["Seven Delta history tables"]
  history --> views["Latest completed batch views"]
  views --> dashboard["Private AI/BI draft"]
  map --> dashboard
  batch --> audit["Successful ingestion manifest"]
  audit --> dashboard
```

## Design decisions

- **Annual batch.** New releases carry revisions. A checksum identifies the bytes, a run ID identifies execution and a business key identifies a row within a revision. The workspace_check job inspects catalog visibility. setup_dev creates schemas and a Volume.
- **Reconciliation.** Preserve the publisher's raw spelling and units in Bronze. Represent domestic and non-domestic sectors separately in Silver. Use combined columns for checks. Summing combined and sector records would double-count demand.
- **Publication.** Each analytics execution uses the MLflow run ID as its batch key. The completion marker advances after table checks. Writes to individual Delta tables are separate transactions. Incomplete history can remain after a failure.
- **Scale.** Local SQLite and Python make the small release easy to test. The cloud job collects a bounded panel of 7,700 rows for driver-side modelling. Moving to household-scale or much finer public aggregates would require rethinking memory limits and computation.
- **Privacy.** No customer details, asset locations or emergency calls enter the workflow. Dashboard points represent districts. The private draft and controlled workspace links are separate from the shareable executive brief.
