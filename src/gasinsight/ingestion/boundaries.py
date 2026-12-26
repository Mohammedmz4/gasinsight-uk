"""Download a simplified 2025 map for display, with an exact code-set gate."""

import hashlib
import json
from datetime import UTC, datetime
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen

from gasinsight.features import ONS, districts
from gasinsight.ingestion.ons import LAYER

URL = LAYER + "/query?" + urlencode({
    "where": "LAD25CD LIKE 'E%' OR LAD25CD LIKE 'S%' OR LAD25CD LIKE 'W%'",
    "outFields": "LAD25CD,LAD25NM", "returnGeometry": "true",
    "outSR": 4326, "maxAllowableOffset": 0.0005, "geometryPrecision": 5,
    "orderByFields": "LAD25CD", "f": "geojson",
})


def check(payload, names):
    if "error" in payload:
        raise ValueError(str(payload["error"]))
    if payload.get("type") != "FeatureCollection" or payload.get("exceededTransferLimit"):
        raise ValueError("Incomplete geography response")
    seen = set()
    for feature in payload["features"]:
        code = feature["properties"]["LAD25CD"]
        geom = feature.get("geometry") or {}
        if code in seen or code not in names:
            raise ValueError(f"Unexpected or repeated district {code}")
        if geom.get("type") not in ("Polygon", "MultiPolygon") or not geom.get("coordinates"):
            raise ValueError(f"Missing polygon for {code}")
        seen.add(code)
    if seen != set(names):
        raise ValueError(f"Missing codes {sorted(set(names) - seen)}")


def main():
    names = districts()
    with urlopen(URL, timeout=180) as response:
        raw = response.read()
    check(json.loads(raw), names)
    digest = hashlib.sha256(raw).hexdigest()
    now = datetime.now(UTC).isoformat()
    folder = Path("data/boundaries") / digest / now.replace(":", "-")
    folder.mkdir(parents=True)
    (folder / "districts.geojson").write_bytes(raw)
    meta = dict(url=URL, retrieved_at_utc=now, sha256=digest, ons_revision=ONS,
                matched=len(names), vintage="2025-12")
    (folder / "manifest.json").write_text(json.dumps(meta, indent=2))
    print(len(names), "matched districts", folder)


if __name__ == "__main__":
    try:
        main()
    except (OSError, KeyError, ValueError) as exc:
        raise SystemExit(str(exc)) from exc
