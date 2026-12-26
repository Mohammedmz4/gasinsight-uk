"""Audit DESNZ codes against December 2025 ONS district attributes."""

import hashlib
import json
import re
from datetime import UTC, datetime
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen

from gasinsight.delta import REV, parse

LAYER = (
    "https://services1.arcgis.com/ESMARspQHYMw9BZ9/ArcGIS/rest/services/"
    "Local_Authority_Districts_DEC_2025_Boundaries_UK_BFC/FeatureServer/0"
)
URL = LAYER + "/query?" + urlencode({
    "where": "LAD25CD LIKE 'E%' OR LAD25CD LIKE 'S%' OR LAD25CD LIKE 'W%'",
    "outFields": "LAD25CD,LAD25NM", "returnGeometry": "false",
    "orderByFields": "LAD25CD", "f": "json",
})


def lookup(payload):
    if "error" in payload:
        raise ValueError(str(payload["error"]))
    if payload.get("exceededTransferLimit") or not payload.get("features"):
        raise ValueError("Incomplete ONS response")
    names = {}
    for feature in payload["features"]:
        fields = feature["attributes"]
        code, name = fields["LAD25CD"], fields["LAD25NM"]
        if not re.fullmatch(r"[ESW][0-9]{8}", code or "") or not (name or "").strip():
            raise ValueError(f"Invalid GB district {code}")
        if code in names:
            raise ValueError(f"Duplicate ONS district {code}")
        names[code] = name
    return names


def audit(rows, names):
    years = {}
    joined = []
    for year, code, region, area, *_ in rows:
        if int(year) < 2015:
            continue
        code = code.strip()
        codes = years.setdefault(year, set())
        if code in codes:
            raise ValueError(f"Duplicate gas key {year} {code}")
        codes.add(code)
        if year == "2025" and code in names:
            joined.append(dict(code=code, region=region, gas_name=area, ons_name=names[code]))
    target = years["2025"]
    return {
        "matched_2025": len(joined),
        "gas_only": sorted(target - names.keys()),
        "ons_only": sorted(names.keys() - target),
        "same_codes_as_2025": sorted(y for y, codes in years.items() if codes == target),
    }, joined


def main():
    rows = parse(Path(f"data/landing/{REV}.csv").read_bytes())
    with urlopen(URL, timeout=60) as response:
        raw = response.read()
    now = datetime.now(UTC).isoformat()
    names = lookup(json.loads(raw))
    report, joined = audit(rows, names)
    digest = hashlib.sha256(raw).hexdigest()
    folder = Path("data/ons") / digest / now.replace(":", "-")
    folder.mkdir(parents=True)
    (folder / "source.json").write_bytes(raw)
    report.update(source=URL, retrieved_at_utc=now, sha256=digest, gas_revision=REV,
                  vintage="2025-12", ons_rows=len(names))
    (folder / "audit.json").write_text(json.dumps(report, indent=2))
    print(json.dumps(report, indent=2))
    if report["gas_only"] or report["ons_only"] or len(joined) != 350:
        raise ValueError("Review coverage before publishing the lookup")
    (folder / "districts_2025.json").write_text(json.dumps(joined, indent=2))
    print(folder)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, OSError) as exc:
        raise SystemExit(str(exc)) from exc
