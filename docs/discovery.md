# DESNZ discovery

Observed preview header in source order, also enforced by the parser

```
Year,LA_Code,Region,LA,Domestic_meters_thouasands,Non_domestic_meters_thousands,All_meters_thousands,Domestic_consumption_GWh,Non_domestic_consumption_GWh,All_consumption_GWh,Domestic_mean_consumption_KWh_per_meter,Non_domestic_mean_consumption_KWh_per_meter,All_mean_consumption_kWh_per_meter,Domestic_median_consumption_kWh_per_meter,Non_domestic_median_consumption_kWh_per_meter,All_median_consumption_kWh_per_meter
```

Year is an integer label. Code, region and LA are text. Twelve decimal measures cover domestic, non-domestic and combined meters (thousands), consumption (GWh), mean and median (kWh per meter). Preserve the misspelling in Bronze. Combined columns overlap sector columns. For a grouped mean use total GWh times 1000 divided by total thousands of meters over matched observations with a positive denominator.

The first 408 preview records span Alnwick to West Lothian before 2006 begins. To reproduce the local extract, take those 16 displayed cells per row, trim display whitespace, retain literal Not set, and write the header and values as UTF-8 CSV with minimal quoting and LF endings. Profile with the local import command.

| 2005 preview | Observed |
|---|---:|
| Rows / distinct LA codes | 408 / 408 |
| Excess Year + LA_Code keys | 0 |
| Missing per median column | 408 |
| Missing per mean column | 4 |
| Missing per other column | 0 |
| Zero combined meters | 4 |

Alnwick (UKC2101) has 9.428 thousand domestic meters and 198.846405 domestic GWh. Isles of Scilly, Na h-Eileanan Siar, Orkney Islands and Shetland Islands show zero combined meters. Missing means remain unknown. The display may substitute Not set for blanks. All codes in this slice start with UK. No obvious national total identified. Inspect other years for aggregates, suppression, encoding and geography changes before enforcing uniqueness across the release. Keep source revision alongside the candidate key. Add sector when reshaping to Silver.

## Full release verification, 26 December 2026

The downloaded file matches the 16-column contract. Its 7,773 records contain 1,182 distinct trimmed code strings and no duplicate year/code pairs. Domestic, non-domestic and combined measures are separate columns. Each median column has 2,838 blanks and each mean has 66. No other missing fields or unparsed numeric tokens. Combined meters are zero on 66 rows. Across all rows the two sector counts sum exactly to combined meters. Maximum absolute consumption discrepancy is 0.000005 GWh (5 Wh), consistent with decimal rounding.

| Years | Rows per year | Code observations |
|---|---:|---|
| 2005–2009 | 408 | UK codes including composite strings |
| 2010–2011 | 376 | Four characters including leading zeros |
| 2012–2013 | 380 | Nine characters |
| 2014 | 371 | 362 codes shared with 2013 |
| 2015–2025 | 350 | Same code set every year |

No exact code overlap across 2009/2010 or 2011/2012. Argyll and Bute, Highland and Moray have composite 2005 codes. Keep those rows intact to avoid multiplying consumption. Use 2015–2025 as a candidate analysis window pending boundary checks. Stable codes alone cannot establish unchanged geography.
