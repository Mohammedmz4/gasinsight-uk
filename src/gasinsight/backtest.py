"""Release-lag development comparison on a single revised gas snapshot."""

import sqlite3
from collections import defaultdict
from contextlib import closing
from datetime import date
from statistics import linear_regression

from gasinsight.analysis import scores, write
from gasinsight.delta import REV

# DESNZ stacked series update history. Only development outcomes through 2023.
RELEASE = {2018: "2019-12-19", 2019: "2020-12-22", 2020: "2022-01-27",
           2021: "2022-12-22", 2022: "2024-01-25", 2023: "2024-12-19"}


def cutoff(year):
    return max(y for y, stamp in RELEASE.items()
               if date.fromisoformat(stamp) <= date(year, 5, 1))


def fit(history, last):
    # Fit a pooled intercept and slope per sector, with a two-year horizon.
    pairs = [(v[y - 2], v[y]) for v in history.values()
             for y in range(2017, last + 1) if y in v and y - 2 in v]
    x, y = zip(*pairs)
    return linear_regression(x, y), len(pairs)


def evaluate(rows):
    histories = defaultdict(lambda: defaultdict(dict))
    weights = {}
    for year, sector, code, meters, gwh in rows:
        if meters:
            histories[sector][code][year] = gwh * 1e6 / meters
            weights[sector, code, year] = meters
    results = []
    for sector, history in sorted(histories.items()):
        pooled = defaultdict(list)
        for year in (2021, 2022, 2023):
            last = cutoff(year)
            if year - last != 2:
                raise ValueError("Review release horizon")
            model, n = fit(history, last)
            errors = defaultdict(list)
            for code, v in history.items():
                if last not in v or year not in v:
                    continue
                x = v[last]
                for method, pred in (("carry", x), ("ols", model.intercept + model.slope*x)):
                    item = (pred - v[year], weights[sector, code, year])
                    errors[method].append(item)
                    pooled[method].append(item)
            for method, items in errors.items():
                results.append(dict(sector=sector, year=year, latest=last, method=method,
                                    training_pairs=n if method == "ols" else 0, **scores(items)))
        for method, items in pooled.items():
            results.append(dict(sector=sector, year="pooled", latest=None, method=method,
                                training_pairs=None, **scores(items)))
    return results


if __name__ == "__main__":
    with closing(sqlite3.connect("file:data/lake.sqlite?mode=ro", uri=True)) as db:
        rows = db.execute("""
            SELECT year, sector, code, meters, gwh FROM silver
            WHERE revision=? AND year BETWEEN 2015 AND 2023
            ORDER BY sector, code, year
        """, (REV,)).fetchall()
    results = evaluate(rows)
    if len(rows) != 6300 or len(results) != 16:
        raise ValueError("Incomplete development panel")
    write("release_backtest.csv", results)
