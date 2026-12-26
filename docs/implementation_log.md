# Implementation log

## 26 December 2026

Phase 0. Checked directory, handoff hashes, git status, uname, Python and CLI versions. Linux x86_64, Python 3.13.5, Git 2.56.1, gh 2.108.0. No Databricks CLI, default profile file or Databricks environment variables detected. Ran git init -b main and python3 -m venv .venv. Added package config, ignores, README and fixture. Existing handoff left local via .git/info/exclude. Used command-local Codex identity because Git identity was unset. Private gh repo create attempt failed on connectivity. No push.

Phase 1. Resolved official asset via GOV.UK. curl and Python download failed DNS. Built ingestion/desnz.py and tests/test_desnz.py, source register and discovery report. Ran README offline tests with seven passes, no failures. Ran module twice on ignored data/preview.csv, 408 rows then unchanged. Download tests use simulated responses. pip could not resolve packages, so Pytest, Ruff and editable installation remain unverified. No ONS file or workspace run.

Next obtain original export, reconcile full profile and geography vintages, then implement Bronze raw records with provenance and Silver typed sector rows with quarantine and reconciliation gates.

## 26 December 2026 — full manual release

Ran python -m gasinsight.ingestion.desnz ~/Downloads/gas_LA_stacked_2005-2025.csv. UTF-8 failed on Ynys Môn. Added a Windows-1252 fallback, original-byte preservation test and decimal sector reconciliation in desnz.py and test_desnz.py. Updated source register and discovery. Repeated the command twice after the fix, producing landed then unchanged for the same 7,773 rows. python -m unittest discover -s tests passed 9/9. Next verify ONS vintages and implement Bronze/Silver with revision-aware keys.

## Phase 2 — local batch

Added src/gasinsight/lake.py, tests/test_lake.py, README instructions and docs/data_dictionary.md. Ran python -m gasinsight.lake data/landing/4ff7bd322b1044039b12419aa0eb4f25.json twice. SQLite recorded 7,773 Bronze, 15,546 Silver, 42 Gold and 0 quarantine rows. Second build reused the revision. Independently grouped original CSV fields with Decimal and checked all 42 area counts, meter totals, GWh sums and weighted ratios. python -m unittest discover -s tests passed 13/13 including blocked duplicate and invalid revisions, checksum failure, reruns and weighted means. Local only. Verify ONS coverage and boundary vintage before spatial analysis. Databricks integration awaits approval.

## GitHub and Databricks setup

Owner selected private GitHub visibility and supplied the Free Edition workspace URL. gh repo create failed on DNS. No origin, push, workspace login or deployment. Added scripts/connect.sh, GitHub Actions Python CI, databricks.yml and a read-only catalog inspection notebook. bash -n passed, GitHub creation path exercised with shell mocks, both YAML documents parsed and 13 local tests passed. CLI missing, so bundle schema validation, remote permissions and CI remain unverified. Next authenticate on a networked machine and verify private origin before any approved push.

## Private origin and OAuth confirmed

Owner terminal verified private Mohammedmz4/gasinsight-uk, saved gasinsight-dev with CLI 1.33.0 and validated dev with one unmatched .env* exclusion. Replaced broad sync with sync.paths limited to notebooks (only workspace_check.py locally). CLI schema supports paths. PYTHONPATH=src .venv/bin/python -m unittest discover -s tests passed 13/13. Agent shell cannot access the desktop OAuth keyring. Repeat strict validation and bundle sync dry run in the authenticated desktop terminal. No push or deployment performed.

## 26 December 2026 — first successful remote checks

Commit 4369e7a pushed to private main. GitHub Actions [Python checks #1](https://github.com/Mohammedmz4/gasinsight-uk/actions/runs/51992335705) completed successfully for this push, verified through GitHub. Owner terminal confirmed strict dev validation, one notebook in the sync preview and deployment version 1 creating workspace_check. [Run 113274473935196](https://dbc-d770efb7-5e68.cloud.databricks.com/jobs/882208783762446/runs/113274473935196) succeeded. Deployment was manual. The CLI summary omitted the SQL results and the agent shell cannot access the desktop keyring. Inspect task output before selecting a catalog. Write privileges, Volume staging and Delta processing remain unverified.

## Workspace inspection and Delta implementation

Owner supplied notebook output confirming workspace.default and seven visible catalogs. Selected workspace with isolated gasinsight_dev_ schemas. Added setup_dev and annual_batch notebooks/jobs, src/gasinsight/delta.py, scripts/run_dev.sh, tests/test_delta.py and README instructions. Pinned CSV passed local parser and classification with 15,546 valid sector records and zero rejects. All 15 unittest tests passed. Verified YAML job notebook paths, compileall and bash -n. CLI strict validation blocked by desktop keyring. Spark unavailable locally. New jobs, managed Volume, Delta MERGE and repeatability on serverless remain unverified. No new remote writes.

## 26 December 2026 — first successful Delta load

Commit 07dbef3 passed [GitHub Actions #2](https://github.com/Mohammedmz4/gasinsight-uk/actions/runs/51993176019). Owner ran git push origin main and bash scripts/run_dev.sh. Strict validation, deployment v2, [setup](https://dbc-d770efb7-5e68.cloud.databricks.com/jobs/607489112504207/runs/808557249953764), Volume upload and [annual batch](https://dbc-d770efb7-5e68.cloud.databricks.com/jobs/696847984818657/runs/778840900074154) succeeded. The batch ran for 51 seconds between reported RUNNING and SUCCESS states. Its mandatory checks established source checksum, Bronze equality, zero rejected rows and revision counts of 7,773 Bronze, 15,546 Silver and 42 Gold. No independent remote measure reconciliation yet. A rerun attempt from the agent shell stopped at desktop keyring access before submission. Next repeat annual_batch from the authenticated terminal and confirm the counts hold.

## 26 December 2026 — same-release rerun verified

Owner ran `databricks bundle run -t dev -p gasinsight-dev annual_batch`. [Second run](https://dbc-d770efb7-5e68.cloud.databricks.com/jobs/696847984818657/runs/947148210759017) succeeded in 33 seconds. Owner SQL results showed two manifest IDs (87fbc3b7c8f34569b4aa69631fffc375 and 2a897207ebc2420d83cddf77ca30fe62), both with 7,773 source rows and SHA-256 f18d355ac9b5d9e991a0cadd588fd28130cb6fab3a2faf9b387bb2e59d1e21fd. Counts after rerun matched first-load gates across Bronze (7,773), Silver (15,546) and Gold (42). This verifies stable counts for this release and separate successful run history. Independent remote measure reconciliation and ONS boundary checks remain open. Saved revision-aware queries in sql/verify_rerun.sql.

## December 2025 geography audit preparation

Added ingestion/ons.py and tests/test_ons.py. Verified 350 DESNZ codes shared by all 11 years from 2015 through 2025. All 18 unittest tests passed. The ONS service metadata confirms the two fields. The local query failed DNS, so actual ONS match counts are pending. Run the README geography command on a networked terminal before mapping.

## Verified ONS lookup and local features

Verified owner download hash and regenerated panel from pinned sources using python -m gasinsight.features. 7,700 rows, 7,632 defined targets and 5,550 complete three-year histories with outcomes. No holdout evaluation. Added boundary fetch and checks. DNS blocked the live geometry request. python -m unittest discover -s tests passed 21/21. No remote deployment. Next verify the map extract and check release timing before forecast evaluation.

## 2025 boundary verification

Verified the owner-supplied GeoJSON digest and ran gasinsight.geography locally. All 228 polygons and 122 multipolygons passed code, label, coordinate bounds and closed ring checks. No full topology check. Both sectors reconciled to SQLite Gold for meters and GWh, with three null ratios each. Added an isolated development job, notebook, staging script and tests. All 24 unittest cases passed, bundle YAML parsed and bash syntax passed. Cloud validation and remote execution pending approval.

## Geography deployment v3 and validation fix

GitHub Actions #3 passed for 784682b. Owner deployed v3 and staged both files. Run 829478730592189 failed after the district MERGE because the count used the gas hash for geography. Corrected publish to join distinct incoming revision keys, including geometry_revision on joined Gold. No table reset needed. 26 tests passed, including post-merge SQL on SQLite with a prepopulated target, missing row and unrelated versions. Local map reconciled again. Databricks validation blocked by desktop keyring. Redeploy the fix and run geography_2025 using the staged files.

## Geography recovery and first descriptive results

Commit 897aabf passed [CI #4](https://github.com/Mohammedmz4/gasinsight-uk/actions/runs/51996476134). Owner validated, redeployed and reran geography_2025. [Run 658507084919117](https://dbc-d770efb7-5e68.cloud.databricks.com/jobs/310666984130730/runs/658507084919117) succeeded in 32 seconds. The job checked 350 Silver districts, the joined measures against gas Silver before publication and 700 Gold rows for the revision pair. No direct inspection of the failed run's table state.

Ran sql/sector_trends.sql against local data/lake.sqlite using Python sqlite3. Verified 22 sector-years with 350 areas each. All 26 unit tests passed. Across the reported areas from 2015 to 2025, domestic meters rose 7.23% while weather-corrected consumption per meter fell 13.46% and total GWh fell 7.20%. Non-domestic meters fell 12.87%, consumption per meter fell 1.91% and GWh fell 14.53%. Ratios use sector totals. These changes do not identify causes or control for customer mix. The latest year has been viewed descriptively. Freeze evaluation rules before model comparisons and document publication lags.

## Regional analysis

Added gasinsight.analysis and tests/test_analysis.py. Ran the module on local SQLite and reconciled 264 regional rows to Gold. Generated 42 retrospective benchmark summaries. An exact floating-point assertion failed by less than 1e-12 and was changed to approximate equality. Reran unittest discovery. See regional_analysis.md for results and release timing limitations. No cloud changes.

## Release-aware development benchmark

Added backtest.py and test_backtest.py. Ran python -m gasinsight.backtest on local Silver. Carry-forward won pooled MAE and RMSE in both sectors. See regional_analysis.md for dates and limitations. Registered the EPC candidate without using its later data in training. No remote changes.

## EPC snapshot

Inspected MHCLG ODS metadata and notes. Ran gasinsight.ingestion.epc twice and gasinsight.epc_analysis locally. Verified all four slopes and HC1 standard errors independently with NumPy design matrices to relative tolerance 1e-9. All 35 tests passed. See docs/epc_analysis.md for coverage, assumptions and limitations. No remote changes.

## Forest and change review

Ran PYTHONPATH=src ~/miniconda3/envs/ai/bin/python -m gasinsight.review twice using installed scikit-learn 1.7.1. Identical metrics hashes. Added optional ml dependency, review module, tests and model card. 38 unittest tests passed with the project environment. Six review flags across 1,388 eligible changes. No remote deployment or MLflow registration. Next investigate the flagged changes and prepare dashboard views.

## Development analytics integration prepared

Added analytics.py, analytics_dev notebook and bundle job, scripts/analytics_dev.sh, tests and documentation. Separated EPC decoding and review computation from local filesystem writes. Ran the shared builder on local Silver with scikit-learn 1.7.1. All seven output counts and keys passed. Compared prior CSVs, with 24 model metric rows matching to 1e-10 relative tolerance and EPC coefficient/interval differences below 1e-12 absolute. All 40 unittest tests passed. YAML parsed and bash syntax passed. MLflow calls tested with a mock only. Desktop keyring blocked strict validation. No push, deployment or live tracking run yet.

## Analytics deployment v4

[GitHub Actions #5](https://github.com/Mohammedmz4/gasinsight-uk/actions/runs/51997907930) passed for d7e04df. Owner ran git push origin main and bash scripts/analytics_dev.sh. Strict validation and EPC upload succeeded. [Databricks run 556477196631750](https://dbc-d770efb7-5e68.cloud.databricks.com/jobs/1052296064631211/runs/556477196631750) succeeded in 94 seconds. The job completed MLflow tracking, seven Delta count checks, view creation and the completion insert. The transcript does not include the MLflow ID or a readback of the views. Added sql/verify_analytics.sql and checked its logic locally on synthetic matching, mixed and missing-run cases. Next validate dashboard queries against the published views.

## AI/BI dashboard draft

Generated dashboards/gasinsight.lvdash.json with five pages, 22 widgets and ten datasets. Added dashboard.py, tests/test_dashboard.py and scripts/check_dashboard.py. The local SQL check returned 700 district-sector rows, 317 EPC observations, 24 model summaries and six alerts. Operations fixtures are synthetic. All 42 unit tests passed. Draft import, SQL warehouse execution, filters and visual rendering remain unverified. No remote changes.

## Dashboard draft and CI correction

Owner created unpublished draft 01f20164b48e1a50848b46d228f37989 and reported a satisfactory initial visual review. CLI readback verified 5 pages, 22 widgets and 10 datasets. Individual interactions and live SQL results have not been independently checked. GitHub Actions #6 failed lint at the single-letter operations schema constant. Renamed the schema constants and included the draft creation helper. Regeneration produced byte-identical dashboard JSON. All 42 unit tests and ten local dataset checks passed. Ruff unavailable locally, pending CI rerun.

## Portfolio handover

Verified [GitHub Actions #7](https://github.com/Mohammedmz4/gasinsight-uk/actions/runs/51999373980) passed on b5780d3. Rewrote the README, moved engineering instructions into the runbook, corrected the source register and added the architecture diagram, one-page executive PDF and Cadent application guide. The brief charts use the 22 rows from sql/sector_trends.sql on local Gold. Verified the single-page PDF visually, checked local Markdown links, reran all 42 unit tests and checked all ten local dashboard datasets. Screenshots omitted at owner request. No publication or workspace changes.
