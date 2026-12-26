# Regional consumption and retrospective benchmarks

Run `PYTHONPATH=src .venv/bin/python -m gasinsight.analysis` after the local batch. The pinned SQLite snapshot produces data/regions.csv and data/benchmarks.csv.

The 12 source regions include separate Inner and Outer London groups. Across 2015–2025 the 350 codes kept the same region labels. Domestic weather-corrected consumption per meter declined everywhere, from a 10.44% fall in Inner London to 15.49% in Scotland. Non-domestic values rose in four regions, led by the East Midlands (+12.72%), while the West Midlands fell 9.48%. Investigate changes in business mix and meter counts before interpreting divergence as efficiency gains or losses.

Regional intensity divides aggregate kWh by aggregate meters. District quartiles give equal weight to each district with meters. All 264 groups reconciled to 22 sector-year Gold totals.

## Development comparison

Pooled mean absolute error in kWh per meter across six annual targets (2018–2023), 2,081 district-years per sector with complete three-year histories and positive target meters. All methods use identical records. The CSV also reports annual MAE, RMSE and target-meter-weighted metrics. Target meters are evaluation weights only.

| Sector | Previous year | Prior three-year mean | Three years earlier |
|---|---:|---:|---:|
| Domestic | 527 | 734 | 930 |
| Non-domestic | 60,521 | 63,756 | 87,656 |

The previous year is a useful retrospective benchmark. These methods use different information dates. [DESNZ release history](https://www.gov.uk/government/statistical-data-sets/stacked-gas-consumption-statistics-data) dates the 2023 release to 19 December 2024 and a correction to December 2025. A previous-year value could be unavailable at forecast time. All inputs are from one revised snapshot, including the longer lag. No operational accuracy claim follows. Years 2024–2025 were excluded from scoring but viewed descriptively. Next specify a common forecast date, recover historical releases where available and apply the same cutoff to every candidate.
