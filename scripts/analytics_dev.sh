#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
export PYTHONPATH=src
hash=$(.venv/bin/python -c 'from gasinsight.ingestion.epc import SHA; print(SHA)')
file=data/landing/$hash.ods
dest=dbfs:/Volumes/workspace/gasinsight_dev_ops/landing/$hash.ods
printf '%s  %s\n' "$hash" "$file" | sha256sum -c -
if [[ -n $(git status --porcelain -- src notebooks databricks.yml) ]]; then
    echo "Uncommitted bundle changes would make the recorded Git revision inaccurate." >&2
    exit 1
fi
opts=(-t dev -p gasinsight-dev)
databricks bundle validate "${opts[@]}" --strict
databricks bundle sync "${opts[@]}" --dry-run
databricks bundle deploy "${opts[@]}"
if ! databricks fs cp "$file" "$dest" -p gasinsight-dev; then
    databricks fs cat "$dest" -p gasinsight-dev | cmp - "$file"
fi
databricks bundle run "${opts[@]}" analytics_dev
