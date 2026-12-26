"""Build a local, retrospective panel from verified release snapshots."""

import csv
import hashlib
import json
from pathlib import Path

from gasinsight.delta import REV, classify, parse
from gasinsight.ingestion.ons import lookup

ONS = "2b548ef46ccef887b2325570f2cfd5924aa0e332c94ebde365b1c7363dceec06"


def districts():
    path = next((Path("data/ons") / ONS).glob("*/source.json"), None)
    if path is None:
        raise ValueError("Pinned ONS response missing")
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != ONS:
        raise ValueError("ONS checksum mismatch")
    return lookup(json.loads(raw))


def panel(records, names):
    values = {}
    for rev, year, code, _, _, sector, meters, gwh, *_ in records:
        if not 2015 <= year <= 2025:
            continue
        key = year, code, sector
        if rev != REV or code not in names or key in values:
            raise ValueError(f"Invalid panel key {key}")
        values[key] = (meters, gwh, gwh * 1e6 / meters if meters else None)
    result = []
    for (year, code, sector), (meters, gwh, target) in sorted(values.items()):
        history = [values.get((year - i, code, sector), (None,) * 3)[2] for i in (1, 2, 3)]
        result.append(dict(
            gas_revision=REV, ons_revision=ONS, year=year, code=code, sector=sector,
            ons_name_2025=names[code] if year == 2025 else None,
            meters=meters, gwh=gwh, target_kwh=target, lag1_kwh=history[0],
            prior3_mean_kwh=sum(history) / 3 if None not in history else None,
        ))
    return result


def main():
    names = districts()
    records, bad = classify(parse(Path(f"data/landing/{REV}.csv").read_bytes()))
    result = panel(records, names)
    if bad or len(names) != 350 or len(result) != 7700:
        raise ValueError("Incomplete panel")
    path = Path("data") / f"panel-{REV}-{ONS}.csv"
    with path.open("w", newline="", encoding="utf8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(result[0]))
        writer.writeheader()
        writer.writerows(result)
    print(path, len(result), "rows")
    for key in ("target_kwh", "lag1_kwh", "prior3_mean_kwh"):
        print(key, sum(r[key] is not None for r in result), "available")
    print("complete cases", sum(r["target_kwh"] is not None and
                                r["prior3_mean_kwh"] is not None for r in result))


if __name__ == "__main__":
    main()
