"""Pinned MHCLG LT 4.1 aggregate EPC snapshot."""

import hashlib
import io
import re
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

SHA = "82d6863cf5cc791f8811a03bb11e4b0dda7b79cdc32319003fdd431bf31e6344"
FILE = Path("data/landing") / f"{SHA}.ods"
NAME = "LT_4_Map_data_-_Median_energy_efficiency_rating_2026.ods"
HEADER = ["Country, Region and Local authority code", "Country, Region and Local authority name",
          "All Dwellings", "Existing Houses", "Existing flats", "New houses", "New flats"]


def parse_rows(rows):
    if rows[3][:7] != HEADER:
        raise ValueError("Unexpected EPC header")
    result = {}
    for row in rows[4:]:
        if not any(row):
            continue
        code = row[0]
        if len(row) < 7 or not re.fullmatch("[EW][0-9]{8}", code) or code in result:
            raise ValueError(f"Invalid or duplicate EPC code {code}")
        result[code] = dict(zip(HEADER[1:7], [row[1], *map(int, row[2:7])]))
    return result


def decode(raw):
    if hashlib.sha256(raw).hexdigest() != SHA:
        raise ValueError("Unexpected EPC revision")
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        root = ET.fromstring(z.read("content.xml"))
    sheet = next(t for t in root.findall(".//{*}table") if "LT_1_1" in t.attrib.values())
    rows = [["".join(c.itertext()).strip() for c in r] for r in sheet.findall(".//{*}table-row")]
    result = parse_rows(rows)
    if len(result) != 318:
        raise ValueError("Incomplete EPC coverage")
    return result


def load(path=FILE):
    raw = path.read_bytes()
    result = decode(raw)
    if not FILE.exists():
        FILE.parent.mkdir(exist_ok=True, parents=True)
        with FILE.open("xb") as stream:
            stream.write(raw)
    elif FILE.read_bytes() != raw:
        raise ValueError("Corrupt staged EPC file")
    return result


if __name__ == "__main__":
    print(len(load(Path.home() / "Downloads" / NAME)), "authorities")
