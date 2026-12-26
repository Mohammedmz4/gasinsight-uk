"""Cross-sectional district associations. No historical model inputs."""

import math
import sqlite3
from collections import defaultdict
from contextlib import closing
from statistics import correlation

from gasinsight.analysis import write
from gasinsight.delta import REV
from gasinsight.ingestion.epc import SHA, load


def join(rows, epc):
    result = []
    seen = set()
    for code, region, meters, gwh in rows:
        if code in seen or code not in epc:
            raise ValueError(f"Unexpected gas key {code}")
        seen.add(code)
        result.append(dict(code=code, region=region, meters=meters,
                           kwh=gwh * 1e6 / meters if meters else None,
                           score=epc[code]["All Dwellings"], gas_revision=REV, epc_revision=SHA))
    if seen != set(epc):
        raise ValueError(f"Unmatched EPC codes {sorted(set(epc) - seen)}")
    return result


def estimate(rows, regional=False, weighted=False):
    groups = defaultdict(list)
    for r in rows:
        if r["kwh"] is not None:
            groups[r["region"] if regional else "all"].append(
                (r["score"], r["kwh"], r["meters"] if weighted else 1))
    centered = []
    for group in groups.values():
        total = sum(w for x, y, w in group)
        mx = sum(w*x for x, y, w in group) / total
        my = sum(w*y for x, y, w in group) / total
        centered.extend((x-mx, y-my, w) for x, y, w in group)
    n = len(centered)
    xx = sum(w*x*x for x, y, w in centered)
    slope = sum(w*x*y for x, y, w in centered) / xx
    meat = sum((w*x*(y-slope*x))**2 for x, y, w in centered)
    se = math.sqrt(meat*n/(n-len(groups)-1)) / xx
    return dict(regional=regional, weighted=weighted, n=n, slope=slope,
                hc1_se=se, low=slope-1.96*se, high=slope+1.96*se)


if __name__ == "__main__":
    with closing(sqlite3.connect("file:data/lake.sqlite?mode=ro", uri=True)) as db:
        rows = join(db.execute("""
            SELECT code,region,meters,gwh FROM silver
            WHERE revision=? AND year=2025 AND sector='domestic'
            AND substr(code,1,1) IN ('E','W') ORDER BY code
        """, (REV,)), load())
    write("epc_join.csv", rows)
    valid = [r for r in rows if r["kwh"] is not None]
    print("Matched", len(rows), "usable", len(valid), "Pearson r",
          correlation([r["score"] for r in valid], [r["kwh"] for r in valid]))
    write("epc_results.csv", [estimate(rows, a, w) for a in (False, True) for w in (False, True)])
