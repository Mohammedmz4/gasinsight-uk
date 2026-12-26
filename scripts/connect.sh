#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
case "${1:-}" in
  github)
    gh auth status --hostname github.com >/dev/null 2>&1 || gh auth login --hostname github.com --web
    owner=$(gh api --hostname github.com user --jq .login)
    repo="$owner/gasinsight-uk"
    if git remote get-url origin >/dev/null 2>&1; then
      case "$(git remote get-url origin)" in
        "https://github.com/$repo"|"https://github.com/$repo.git"|"git@github.com:$repo.git") ;;
        *) echo "Unexpected origin. Stopping without changing it." >&2; exit 1 ;;
      esac
    elif ! gh repo view "github.com/$repo" >/dev/null 2>&1; then
      GH_HOST=github.com gh repo create "$repo" --private --source=. --remote=origin
    fi
    [[ $(gh repo view "github.com/$repo" --json visibility --jq .visibility) == PRIVATE ]] ||
      { echo "Private visibility could not be verified." >&2; exit 1; }
    git remote get-url origin >/dev/null 2>&1 || git remote add origin "https://github.com/$repo.git"
    echo "Verified private repository $repo. No commits pushed."
    ;;
  databricks)
    command -v databricks >/dev/null || {
      echo 'Install the Databricks CLI from https://docs.databricks.com/aws/en/dev-tools/cli/install' >&2
      exit 1
    }
    host=https://dbc-d770efb7-5e68.cloud.databricks.com
    profile=gasinsight-dev
    databricks auth login --host "$host" --profile "$profile"
    databricks current-user me --profile "$profile" >/dev/null
    databricks bundle validate -t dev --profile "$profile"
    ;;
  *) echo "Usage: bash scripts/connect.sh github|databricks" >&2; exit 2 ;;
esac
