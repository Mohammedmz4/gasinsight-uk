# Energy efficiency and domestic gas intensity

Run from the repository root after the local Silver build with the original MHCLG file in Downloads.

```bash
export PYTHONPATH=src
.venv/bin/python -m gasinsight.ingestion.epc
.venv/bin/python -m gasinsight.epc_analysis
```

The first command verifies and stages the pinned workbook. The second generates data/epc_join.csv and data/epc_results.csv. See [source register](source_register.md).

All 318 authorities matched by code. Isles of Scilly had no domestic meters, leaving 317 observations. The response is weather-corrected 2025 domestic GWh times one million divided by meters. The predictor is the all-dwelling median EPC score. Pearson correlation was −0.090.

| Comparison | kWh per meter per EPC point | Approximate 95% interval |
|---|---:|---:|
| Equal weight per authority | −60 | −138 to +18 |
| Domestic meter weighted | −137 | −227 to −47 |
| Within region, equal weight | −96 | −164 to −27 |
| Within region, meter weighted | −133 | −203 to −62 |

The pooled equal-weight estimate is imprecise. Within DESNZ regions, higher scores were associated with less gas use. Weighting gives larger gas markets more influence. These are separate descriptive comparisons. Region intercepts remove regional level differences. HC1 intervals allow unequal residual variance but assume independent authorities and omit spatial correlation and uncertainty in EPC coverage.

Use the results to prioritise investigation of housing mix, heating fuel and sample coverage. The EPC sample includes homes without gas and reflects different assessment dates. Floor area, occupancy and income may confound results. The time windows overlap only partly. No household retrofit savings or causal effects can be inferred. Keep the 2026 release outside historical forecast features.
