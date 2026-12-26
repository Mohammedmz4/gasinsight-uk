# Cadent application • Associate Data Science Analyst

## CV project entry

**GasInsight UK | Independent data science project | Python, SQL, Databricks, Delta Lake, MLflow**

- Built and deployed a Databricks pipeline for 21 years of public gas data, transforming 7,773 source records into 15,546 sector records and verifying stable counts on repeat runs.
- Matched 350 districts to ONS geography and delivered a five-page AI/BI dashboard draft. Identified a 13.46% decline in domestic consumption per meter despite 7.23% growth in meter numbers over 2015–2025.
- Compared regression and random forest models with a publication-aware baseline across 2,082 district-year-sector observations. Retained the baseline after it achieved lower pooled mean absolute error in both sectors.

## Short application paragraph

My experience in emergency call handling at Cadent showed me why evidence and careful communication matter in a utility. I built GasInsight UK independently using public statistics to explore longer-term demand. I separated changes in meter numbers from changes in consumption per meter, tested competing forecasts and built a dashboard for reviewing unusual movements. The work taught me to check what information an analyst could actually have used at the time, explain uncertainty and distinguish a statistical signal from an operational incident.

## Interview opening

“I wanted to understand how domestic gas use could fall while more meters were being served. I built a reproducible Databricks pipeline and matched 350 districts to public boundaries. Over ten years, domestic gas per meter fell about 13.5%, enough to outweigh 7.2% meter growth. For non-domestic customers, the meter count itself fell nearly 13%. I’d take different questions to a planning team for each sector. I also tested whether a more complex forecast improved on the last published value. In the development years it didn’t, so I kept the simpler benchmark.”

## Questions to practise

**Why use aggregate consumption divided by aggregate meters?** A simple average gives a small district as much weight as a large one. For the regional meter-level average I divide total GWh multiplied by one million by the number of meters. A district with zero meters has an undefined ratio.

**Describe a failure you diagnosed.** The geography job reported zero districts after a merge. The validation query had used the gas checksum for the boundary rows. I corrected the check to use the incoming revision keys, tested missing rows and older snapshots, then reran without deleting data. The job passed its 350-district and 700-sector-row checks.

**How did you address leakage?** I simulated a 1 May forecast date for each 2021–2023 target. The last published observation was two gas years earlier. Training stopped at that point. I excluded the later EPC sample. Earlier snapshots could still differ because the source was revised, so the results are retrospective.

**Why retain carry-forward?** Domestic MAE was 1,524 kWh per meter versus 1,567 for regression and 1,570 for the forest. The same ranking advantage held for carry-forward in non-domestic data. Only three development years were available. I would test a future unseen release before recommending deployment.

**What would you do with an alert?** Broadland’s non-domestic use per meter rose about 186% in 2024 while its meter count fell from 255 to 248. I would verify the source revision, check classification and large-user composition, then discuss context with an analyst. Aggregate annual data cannot diagnose physical faults.

**What can you say about EPCs?** A one-point higher district median score was associated with about 96 kWh lower domestic use per meter after adjusting for region with equal district weights. The approximate 95% interval was −164 to −27. The unadjusted interval crossed zero. EPC coverage, dwelling mix and overlapping time periods limit interpretation.

## Three-minute walkthrough without screenshots

1. **0:00–0:45** Open the executive brief. Explain the different roles of meter growth and intensity in each sector.
2. **0:45–1:30** Show the architecture diagram. Walk through one release and the checksum incident.
3. **1:30–2:15** Open the model card. Compare baseline and forest errors and explain the publication lag.
4. **2:15–3:00** Discuss the six review cases and the trade-off between alert volume and threshold. Close with how you would validate a new release.

Keep the workspace private. Use the brief and model card if live access is unavailable. Describe the development deployment, manual release process and draft dashboard accurately.
