# Local batch contract

SQLite prototype. Delta deployment and ONS mapping remain pending. Always filter by revision (SHA-256 of the landed bytes). Do not sum across revisions.

- runs records the first ingestion run ID used to build each revision, UTC build time, status and source/rejected row counts. Repeated builds return the recorded status.
- bronze keys each JSON object of original CSV strings by revision and one-based data record number. The original bytes remain in landing.
- quarantine uses the same key plus run ID and reason. A bad row blocks the entire revision from Silver and Gold. Structural or checksum failures abort before Bronze. Ingestion also rejects invalid keys and nonfinite values before landing.
- silver has two rows per valid source record. Key fields are revision, integer gas year, trimmed source code (text) and sector (domestic or non_domestic). Area and region are source labels. Composite codes remain intact. No boundary vintage inferred. Meters are whole counts, GWh is consumption, and nullable published mean and median are kWh per meter. Zero meters force null ratios. Combined columns are checks only.
- gold groups by revision, gas year and sector. It counts source areas and zero-meter areas, sums meters and GWh, and divides total kWh by total meters with null for zero denominator. These are sums of listed areas pending geography validation.

Hard gates include duplicate trimmed keys, missing labels, invalid or negative measures, fractional meters, inconsistent sector totals and consumption with no meters. Decimal checks require exact meter agreement and allow at most 0.000005 GWh difference per row, the observed release maximum. Review changes on later releases. SQLite stores analytical energy measures as floating point. Missing published statistics and zero meters are allowed. Year presence and row counts for local imports require separate release review.

## Local analytical panel

One row per year, source code and sector for the pinned 2015–2025 revisions. The ONS name is display-only in 2025. Meters and GWh are contemporaneous outcomes. Target kWh per meter is blank for zero meters. Lag 1 and the prior three-year arithmetic mean require exact calendar labels and use only earlier gas years for that code and sector. Treat these features as retrospective until release dates and historical revisions are accounted for. Code continuity cannot rule out boundary changes.
