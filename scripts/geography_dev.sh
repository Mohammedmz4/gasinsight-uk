#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
export PYTHONPATH=src
.venv/bin/python -m gasinsight.geography
opts=(-t dev -p gasinsight-dev)
databricks bundle validate "${opts[@]}" --strict
databricks bundle sync "${opts[@]}" --dry-run
databricks bundle deploy "${opts[@]}"
stage_geography() {
    local hash=$1 suffix=$2 file=$3
    local dest="dbfs:/Volumes/workspace/gasinsight_dev_ops/landing/$hash.$suffix"
    printf '%s  %s\n' "$hash" "$file" | sha256sum -c -
    if ! databricks fs cp "$file" "$dest" -p gasinsight-dev; then
        databricks fs cat "$dest" -p gasinsight-dev | cmp - "$file"
    fi
}
ons=$(.venv/bin/python -c 'from gasinsight.features import ONS; print(ONS)')
geo=$(.venv/bin/python -c 'from gasinsight.geography import GEO; print(GEO)')
stage_geography "$ons" json data/ons/"$ons"/*/source.json
stage_geography "$geo" geojson data/boundaries/"$geo"/*/districts.geojson
databricks bundle run "${opts[@]}" geography_2025
