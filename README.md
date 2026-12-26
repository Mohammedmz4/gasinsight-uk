# GasInsight UK

Local discovery and batch ingestion for a public, aggregate GB gas consumption portfolio project. No operational or fault inference. See [source register](docs/source_register.md), [discovery](docs/discovery.md) and [implementation log](docs/implementation_log.md).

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

## Workspace handoff

Free Edition is provisional. After approval confirm workspace, Python compatibility and Volume permissions. Stage the verified CSV and matching manifest together under /Volumes/<catalog>/<schema>/<volume>/desnz/<sha256>/ using workspace upload if outbound access is restricted. Recheck checksum and row count before Bronze. No remote resources configured.

## Local Bronze, Silver and Gold

Use the run_id printed by the ingestion command above. Replace RUN_ID with that value.

```bash
python -m gasinsight.lake data/landing/RUN_ID.json
```

Use a manifest generated after encoding detection was added. For an older manifest, rerun ingestion first. The ignored data/lake.sqlite stores each source hash once. Use --database data/rebuild.sqlite to test changed transformation logic on a fresh database. See [table contracts](data_dictionary.md). The local runner accepts partial fixture releases, so select the verified hash from the [source register](source_register.md) for analysis.

## Connect from a networked terminal

Run `bash scripts/connect.sh github` to create or verify a private gasinsight-uk repository under your signed-in personal GitHub account and configure origin. Check the selected account first with gh auth status. No push is included. After an approved push to main, GitHub Actions runs Ruff, Pytest and a wheel build. Check your included Actions allowance before enabling runs.

Install the [Databricks CLI](https://docs.databricks.com/aws/en/dev-tools/cli/install) and run `bash scripts/connect.sh databricks` to sign in via browser, save the local gasinsight-dev profile and validate the dev bundle. Use a dedicated profile name. Keep authentication files outside Git. Validation does not deploy or run the job. The bundle currently defines only a catalog inspection notebook. Confirm serverless jobs, a writable catalog and Volume access before adapting the local pipeline to Delta.
