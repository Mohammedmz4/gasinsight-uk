# District intensity development comparison

Use only for retrospective aggregate analysis. The release schedule, revised snapshot and 1 May cutoffs follow [the regression comparison](regional_analysis.md). For each sector and target in 2021–2023, train on two-year relative changes ending no later than the latest available year. Predict from log kWh per meter and log meter count at that earlier observation. Apply the predicted proportional change to the starting intensity. The scikit-learn random forest uses 150 trees, maximum depth 5, minimum leaf size 30 and seed 42. Positive meters and consumption required. No hyperparameter search.

| Sector | Method | MAE | RMSE | Meter-weighted MAE | Meter-weighted RMSE |
|---|---|---:|---:|---:|---:|
| Domestic | Carry | 1524 | 1730 | 1511 | 1718 |
| Domestic | Forest | 1570 | 1776 | 1576 | 1782 |
| Non-domestic | Carry | 75511 | 132886 | 57712 | 102066 |
| Non-domestic | Forest | 77227 | 134546 | 59153 | 104296 |

Units are kWh per meter across 1,041 observations per sector. Target meters weight only evaluation. Retain carry-forward as the benchmark. Three years and revised records limit generalisation. No deployment or operational forecast claim.

## Change review

For each sector and year subtract the cross-district median log change from each annual log change in consumption per meter. Flag absolute differences strictly above the nearest-rank 99th percentile of absolute deviations pooled over 2021–2023. This compares contemporaneous peers after outcomes arrive. Common shifts are removed. Three zero-meter districts per sector-year are excluded. There are no verified incident labels.

| Review count | 97.5th | 99th | 99.5th |
|---|---:|---:|---:|
| Domestic 2024 | 2 | 1 | 1 |
| Domestic 2025 | 8 | 3 | 0 |
| Non-domestic 2024 | 4 | 2 | 2 |
| Non-domestic 2025 | 2 | 0 | 0 |

Each cell covers 347 eligible areas. Examine revisions, meter counts, customer mix and denominator changes first. Flags do not imply physical faults. The 2024–2025 outcomes have been examined descriptively and cannot serve as fully blind validation data.
