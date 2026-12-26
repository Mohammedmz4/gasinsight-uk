#!/usr/bin/env bash
# Explicit development deployment, storage creation and pinned release load.
set -euo pipefail
cd "$(dirname "$0")/.."
hash=f18d355ac9b5d9e991a0cadd588fd28130cb6fab3a2faf9b387bb2e59d1e21fd
file=data/landing/$hash.csv
dest=dbfs:/Volumes/workspace/gasinsight_dev_ops/landing/$hash.csv
printf '%s  %s\n' "$hash" "$file" | sha256sum -c -
opts=(-t dev -p gasinsight-dev)
databricks bundle validate "${opts[@]}" --strict
databricks bundle sync "${opts[@]}" --dry-run
databricks bundle deploy "${opts[@]}"
databricks bundle run "${opts[@]}" setup_dev
if ! databricks fs cp "$file" "$dest" -p gasinsight-dev; then
    # A repeated upload can fail if the destination already exists.
    databricks fs cat "$dest" -p gasinsight-dev | cmp - "$file"
fi
databricks bundle run "${opts[@]}" annual_batch
