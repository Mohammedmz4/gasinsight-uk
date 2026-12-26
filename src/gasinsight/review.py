"""Retrospective forest comparison and robust cross-sectional review."""

import math
import sqlite3
from collections import defaultdict
from contextlib import closing
from statistics import median

from gasinsight.analysis import scores, write
from gasinsight.backtest import cutoff
from gasinsight.delta import REV


def features(point):
    intensity, meters, _ = point
    return [math.log(intensity), math.log(meters)]


def training(history, last):
    samples = []
    for series in history.values():
        for y in range(2017, last + 1):
            if y in series and y - 2 in series:
                start = series[y - 2]
                samples.append((features(start), series[y][0] / start[0] - 1))
    return samples


def compare(history, sector):
    from sklearn.ensemble import RandomForestRegressor

    predictions = []
    for year in (2021, 2022, 2023):
        last = cutoff(year)
        if last != year - 2:
            raise ValueError("Unverified release horizon")
        x, y = zip(*training(history, last))
        model = RandomForestRegressor(n_estimators=150, min_samples_leaf=30,
                                      max_depth=5, random_state=42, n_jobs=1)
        model.fit(x, y)
        codes = [c for c, v in history.items() if last in v and year in v]
        changes = model.predict([features(history[c][last]) for c in codes])
        for code, change in zip(codes, changes):
            base = history[code][last][0]
            actual, weight, _ = history[code][year]
            predictions.append(dict(sector=sector, code=code, year=year, latest=last,
                                    actual=actual, meters=weight, carry=base,
                                    forest=base*(1+float(change)), revision=REV))
    return predictions


def deviations(history, year):
    changes = {}
    for code, series in history.items():
        if year in series and year-1 in series:
            changes[code] = math.log(series[year][0]/series[year-1][0])
    center = median(changes.values())
    return {code: (value, center, abs(value-center)) for code, value in changes.items()}


def review(history, sector, quantile=0.99):
    reference = sorted(d for year in (2021, 2022, 2023)
                       for _, _, d in deviations(history, year).values())
    threshold = reference[math.ceil(quantile*len(reference))-1]
    results = []
    for year in (2024, 2025):
        for code, (change, center, distance) in deviations(history, year).items():
            current, meters, area = history[code][year]
            prior, previous_meters, _ = history[code][year-1]
            results.append(dict(year=year, sector=sector, code=code, area=area,
                                prior_kwh=prior, current_kwh=current, meters=meters,
                                prior_meters=previous_meters, change_pct=100*math.expm1(change),
                                median_pct=100*math.expm1(center), distance=distance,
                                threshold=threshold, flagged=distance > threshold,
                                direction="above median" if change > center else "below or equal",
                                revision=REV, rule="sector_log_change_v1"))
    return results


def main():
    with closing(sqlite3.connect("file:data/lake.sqlite?mode=ro", uri=True)) as db:
        rows = db.execute("""
            SELECT sector,code,year,meters,gwh,area FROM silver
            WHERE revision=? AND year BETWEEN 2015 AND 2025 ORDER BY sector,code,year
        """, (REV,)).fetchall()
    metrics, predictions, reviews, sensitivity = calculate(rows)
    write("review_sensitivity.csv", sensitivity)
    write("forest_metrics.csv", metrics)
    write("forest_predictions.csv", predictions)
    write("change_review.csv", sorted(reviews, key=lambda r: -r["distance"]))


def calculate(rows):
    history = defaultdict(lambda: defaultdict(dict))
    if len(rows) != 7700:
        raise ValueError("Incomplete panel")
    for sector, code, year, meters, gwh, area in rows:
        if meters > 0 and gwh > 0:
            history[sector][code][year] = (gwh*1e6/meters, meters, area)
    metrics, predictions, reviews, sensitivity = [], [], [], []
    for sector, series in history.items():
        pred = compare(series, sector)
        predictions.extend(pred)
        for fold in (2021, 2022, 2023, "pooled"):
            for method in ("carry", "forest"):
                items = [(p[method]-p["actual"], p["meters"]) for p in pred
                         if fold == "pooled" or p["year"] == fold]
                metrics.append(dict(sector=sector, fold=fold, method=method, **scores(items)))
        reviews.extend(review(series, sector))
        for q in (0.975, 0.99, 0.995):
            candidates = review(series, sector, q)
            for year in (2024, 2025):
                sample = [r for r in candidates if r["year"] == year]
                sensitivity.append(dict(sector=sector, year=year, quantile=q,
                                        threshold=sample[0]["threshold"], eligible=len(sample),
                                        flagged=sum(r["flagged"] for r in sample)))
    return metrics, predictions, reviews, sensitivity


if __name__ == "__main__":
    main()
