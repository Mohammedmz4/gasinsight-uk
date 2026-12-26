"""Inspect a pinned DESNZ release without modifying source values."""

import argparse
import csv
import hashlib
import io
import json
from collections import Counter
from datetime import UTC, datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path
from urllib.request import urlopen
from uuid import uuid4

URL = "https://assets.publishing.service.gov.uk/media/6b216830e5a4867a05ed26a9/gas_LA_stacked_2005-2025.csv"
HEADER = (
    "Year",
    "LA_Code",
    "Region",
    "LA",
    "Domestic_meters_thouasands",
    "Non_domestic_meters_thousands",
    "All_meters_thousands",
    "Domestic_consumption_GWh",
    "Non_domestic_consumption_GWh",
    "All_consumption_GWh",
    "Domestic_mean_consumption_KWh_per_meter",
    "Non_domestic_mean_consumption_KWh_per_meter",
    "All_mean_consumption_kWh_per_meter",
    "Domestic_median_consumption_kWh_per_meter",
    "Non_domestic_median_consumption_kWh_per_meter",
    "All_median_consumption_kWh_per_meter",
)


def profile(raw: bytes) -> dict:
    encoding = "utf-8-sig"
    try:
        text = raw.decode(encoding)
    except UnicodeDecodeError:
        # The December 2026 download contains Windows smart quotes and Welsh names.
        encoding = "cp1252"
        text = raw.decode(encoding)
    reader = csv.reader(io.StringIO(text, newline=""), strict=True)
    gaps = {"meters_thousands": Decimal(0), "consumption_GWh": Decimal(0)}
    checked = Counter()
    if tuple(next(reader, [])) != HEADER:
        raise ValueError("Unexpected DESNZ header. Check the release or HTML response.")
    keys, years, missing, tokens = Counter(), Counter(), Counter(), Counter()
    zero = 0
    for row in reader:
        if len(row) != len(HEADER):
            raise ValueError(f"Line {reader.line_num} expects {len(HEADER)} fields")
        year, code = (v.strip() for v in row[:2])
        if year not in YEARS or not code or code == "Not set":
            raise ValueError(f"Invalid year or LA code at line {reader.line_num}")
        keys[year, code] += 1
        years[year] += 1
        measures = {}
        for i, (name, value) in enumerate(zip(HEADER, row)):
            value = value.strip()
            if value in ("", "Not set"):
                missing[name] += 1
            elif i >= 4:
                try:
                    number = Decimal(value)
                except InvalidOperation:
                    tokens[f"{name}={value}"] += 1
                    continue
                if not number.is_finite():
                    raise ValueError(f"Nonfinite {name} at line {reader.line_num}")
                measures[i] = number
                if i == 6 and number == 0:
                    zero += 1
        for start, unit in zip((4, 7), gaps):
            if all(i in measures for i in range(start, start + 3)):
                difference = measures[start] + measures[start + 1] - measures[start + 2]
                gaps[unit] = max(gaps[unit], abs(difference))
                checked[unit] += 1
    if not keys:
        raise ValueError("No data rows")
    return {
        "sha256": hashlib.sha256(raw).hexdigest(),
        "encoding": encoding,
        "totals_checked": dict(checked),
        "max_absolute_gap": {unit: str(gaps[unit]) for unit in checked},
        "rows": years.total(),
        "years": dict(years),
        "distinct_codes": len({code for _, code in keys}),
        "duplicate_key_excess": years.total() - len(keys),
        "missing": dict(missing),
        "unparsed_measures": dict(tokens),
        "zero_all_meters": zero,
    }


YEARS = {str(y) for y in range(2005, 2026)}


def ingest(root: Path, path: Path | None = None) -> dict:
    if path is None:
        with urlopen(URL, timeout=60) as response:
            raw = response.read()
    else:
        raw = path.read_bytes()
    now = datetime.now(UTC).isoformat()
    result = profile(raw)
    if path is None and set(result["years"]) != YEARS:
        raise ValueError("Incomplete download. Expected 2005 through 2025.")
    root.mkdir(parents=True, exist_ok=True)
    target = root / (result["sha256"] + ".csv")
    try:
        with target.open("xb") as stream:
            stream.write(raw)
        status = "landed"
    except FileExistsError:
        if target.read_bytes() != raw:
            raise ValueError("Stored snapshot failed integrity check") from None
        status = "unchanged"
    result.update(
        source_id="desnz_la" if path is None else "local_desnz_format",
        source=URL if path is None else str(path),
        source_version=result["sha256"],
        retrieved_at_utc=now if path is None else None,
        inspected_at_utc=now,
        file=target.name,
        status=status,
        run_id=uuid4().hex,
    )
    with (root / (result["run_id"] + ".json")).open("x") as stream:
        json.dump(result, stream, indent=2)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("path", nargs="?", type=Path, help="Omit to download DESNZ")
    args = parser.parse_args()
    try:
        print(json.dumps(ingest(Path("data/landing"), args.path), indent=2))
    except (OSError, ValueError, csv.Error) as exc:
        parser.error(str(exc))
