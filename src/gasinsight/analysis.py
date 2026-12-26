"""Regional EDA and retrospective benchmarks on the pinned local Silver snapshot."""

import csv
import math
import sqlite3
from collections import defaultdict
from contextlib import closing
from pathlib import Path
from statistics import median, quantiles

from gasinsight.delta import REV


def describe(rows):
    meters = sum(m for m, _ in rows)
    gwh = math.fsum(g for _, g in rows)
    ratios = [g * 1e6 / m for m, g in rows if m]
    q = quantiles(ratios, n=4, method="inclusive") if len(ratios) > 1 else ratios * 3
    return dict(areas=len(rows), zero_meter_areas=len(rows) - len(ratios),
                meters=meters, gwh=gwh, kwh_per_meter=gwh * 1e6 / meters if meters else None,
                district_q25=q[0] if q else None, district_median=median(ratios) if ratios else None,
                district_q75=q[2] if q else None)


def predictions(history, year):
    values = [history.get(year - i) for i in (1, 2, 3)]
    if None in values:
        return {}
    return {"previous": values[0], "mean3": math.fsum(values) / 3, "lag3": values[2]}


def scores(errors):
    weight = sum(w for _, w in errors)
    return dict(n=len(errors), mae=sum(abs(e) for e, _ in errors) / len(errors),
                rmse=math.sqrt(sum(e**2 for e, _ in errors) / len(errors)),
                weighted_mae=sum(abs(e)*w for e, w in errors) / weight,
                weighted_rmse=math.sqrt(sum(e**2*w for e, w in errors) / weight))


def write(name, rows):
    with Path("data", name).open("w", newline="", encoding="utf8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def main():
    groups, histories, errors = defaultdict(list), defaultdict(dict), defaultdict(list)
    with closing(sqlite3.connect("file:data/lake.sqlite?mode=ro", uri=True)) as db:
        rows = db.execute("""
            SELECT year, region, code, sector, meters, gwh FROM silver
            WHERE revision=? AND year BETWEEN 2015 AND 2025 ORDER BY year, code, sector
        """, (REV,)).fetchall()
        gold = db.execute("SELECT year,sector,meters,gwh FROM gold WHERE revision=? "
                          "AND year BETWEEN 2015 AND 2025", (REV,)).fetchall()
    for year, region, code, sector, meters, gwh in rows:
        groups[year, sector, region].append((meters, gwh))
        history = histories[code, sector]
        if year in history:
            raise ValueError("Duplicate district year")
        history[year] = gwh * 1e6 / meters if meters else None
    if len(histories) != 700 or len(rows) != 7700 or len(groups) != 264 or len(gold) != 22:
        raise ValueError("Unexpected panel coverage")
    regional = [dict(year=y, sector=s, region=r, **describe(values))
                for (y, s, r), values in sorted(groups.items())]
    for year, sector, meters, gwh in gold:
        parts = [r for r in regional if r["year"] == year and r["sector"] == sector]
        if sum(p["meters"] for p in parts) != meters or not math.isclose(
            math.fsum(p["gwh"] for p in parts), gwh, rel_tol=1e-12
        ):
            raise ValueError("Regional measures do not reconcile to Gold")
    for year, _, code, sector, meters, _ in rows:
        if 2018 <= year <= 2023 and meters:
            h = histories[code, sector]
            for method, estimate in predictions(h, year).items():
                for fold in (str(year), "pooled"):
                    errors[sector, fold, method].append((estimate - h[year], meters))
    results = [dict(sector=s, fold=f, method=m, **scores(e))
               for (s, f, m), e in sorted(errors.items())]
    write("regions.csv", regional)
    write("benchmarks.csv", results)
    print(len(regional), "regional rows reconciled;", len(results), "benchmark summaries")


if __name__ == "__main__":
    main()
