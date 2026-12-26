"""Create or verify a personal AI/BI draft without updating or publishing it."""
import json
import subprocess
from pathlib import Path

TITLE = "GasInsight UK - Demand and energy transition"
PROFILE = "gasinsight-dev"
FILE = Path(__file__).resolve().parents[1] / "dashboards/gasinsight.lvdash.json"


def cli(*args):
    raw = subprocess.check_output(["databricks", *args, "-p", PROFILE, "-o", "json"])
    return json.loads(raw)


def items(data, key):
    return data if isinstance(data, list) else data.get(key, [])


def main():
    draft = FILE.read_text()
    expected = json.loads(draft)
    home = "/Users/" + cli("current-user", "me")["userName"]
    found = [d for d in items(cli("lakeview", "list"), "dashboards")
             if d.get("display_name") == TITLE]
    if len(found) > 1:
        raise SystemExit("Multiple matching dashboards. No changes made.")
    if found:
        ident = found[0]["dashboard_id"]
        print("Checking existing dashboard", ident)
    else:
        warehouses = items(cli("warehouses", "list"), "warehouses")
        running = [w for w in warehouses if w.get("state") == "RUNNING"]
        options = ["--warehouse-id", (running or warehouses)[0]["id"]] if warehouses else []
        result = cli("lakeview", "create", "--display-name", TITLE, "--parent-path", home,
                     "--serialized-dashboard", draft, *options)
        ident = result["dashboard_id"]
        print("Created draft", ident)
    saved = cli("lakeview", "get", ident)
    if saved.get("parent_path", home).removeprefix("/Workspace") != home:
        raise SystemExit("Check dashboard folder. No existing dashboard was modified.")
    actual = json.loads(saved["serialized_dashboard"])

    def structure(doc):
        return ([d["name"] for d in doc["datasets"]],
                [(p["name"], len(p["layout"])) for p in doc["pages"]])

    if structure(expected) != structure(actual):
        raise SystemExit("Saved structure differs. Inspect the existing draft before retrying.")
    print("Verified", len(actual["pages"]), "pages,",
          sum(len(p["layout"]) for p in actual["pages"]), "widgets,",
          len(actual["datasets"]), "datasets")
    print("Open AI/BI Dashboards and select", TITLE)


if __name__ == "__main__":
    try:
        main()
    except subprocess.CalledProcessError as exc:
        raise SystemExit(exc.returncode) from None
