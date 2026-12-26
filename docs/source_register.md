# Source register

## DESNZ annual local authority gas

Department for Energy Security and Net Zero. Contains public sector information licensed under the [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/) except where otherwise stated. [Release](https://www.gov.uk/government/statistical-data-sets/stacked-gas-consumption-statistics-data) updated 17 December 2026, [CSV](https://assets.publishing.service.gov.uk/media/6b216830e5a4867a05ed26a9/gas_LA_stacked_2005-2025.csv), [preview](https://www.gov.uk/csv-preview/6b216830e5a4867a05ed26a9/gas_LA_stacked_2005-2025.csv). Annual, 2005–2025 advertised, 1.11 MB. Great Britain, weather corrected. The [2025 summary](https://assets.publishing.service.gov.uk/media/6b22aa11963d6bb841d0c96f/Subnational-electricity-and-gas-consumption-summary-report-2025.pdf) gives mid-May 2025 to mid-May 2026 for gas year 2025. Confirm older conventions separately.

Preview accessed 26 December 2026. Local 2005 extract inspected 2026-12-26T18:28:48Z. Its SHA-256 is 2a23d704778099f128e2434c073af6e06de7a11b7346c6cb7a7b35d3969f52ac. See full download below. See [profile](discovery.md) for units and missingness.

## ONS geography

[Office for National Statistics Open Geography Portal](https://geoportal.statistics.gov.uk/). Pending download and product-specific licence check. Select district boundaries and historical lookup by observed code vintage. Validate code uniqueness, unmatched codes and one-to-many changes before mapping. Never infer continuity from names.

## Original manual download

Owner supplied gas_LA_stacked_2005-2025.csv from the release above. Exact retrieval time unknown. First inspected successfully 2026-12-26T18:36:58Z, 1,165,791 bytes, Windows-1252 compatible. SHA-256 f18d355ac9b5d9e991a0cadd588fd28130cb6fab3a2faf9b387bb2e59d1e21fd. Local manifest 4ff7bd322b1044039b12419aa0eb4f25.json under data/landing.

## December 2025 GB district code audit

[ONS LAD December 2025 UK full clipped layer 0](https://services1.arcgis.com/ESMARspQHYMw9BZ9/ArcGIS/rest/services/Local_Authority_Districts_DEC_2025_Boundaries_UK_BFC/FeatureServer/layers). Query LAD25CD and LAD25NM for England, Scotland and Wales only, without geometry. Source: Office for National Statistics licensed under the Open Government Licence v.3.0. Contains OS data © Crown copyright and database right 2025. [Licence guidance](https://www.ons.gov.uk/methodology/geography/licences/). Snapshot vintage December 2025. Retrieval timestamp, hash and missing codes recorded on successful download in data/ons. Check release metadata before substituting another vintage.

ONS attribute response retrieved 2026-12-26T19:06:46.280810Z. Verified SHA-256 2b548ef46ccef887b2325570f2cfd5924aa0e332c94ebde365b1c7363dceec06. All 350 GB codes matched the DESNZ 2025 slice in both directions. 22 labels differ by exact string comparison. Polygon retrieval is separate and pending.

GB district display geometry from the same ONS layer retrieved 2026-12-26T19:16:37.278471Z. SHA-256 853c1be27b61ad83ef2ea7a479a15d8ae6c3e0baec98818833cebe0c74a8b237. EPSG:4326, simplified by the service with maximum offset 0.0005 degrees and five decimal places. All 350 codes and ONS labels verified. Use the ONS and OS attribution above. Unsuitable for precise area measurements.

## EPC candidate for descriptive analysis

[MHCLG annual tables](https://www.gov.uk/government/statistical-data-sets/live-tables-on-energy-performance-of-new-and-existing-dwellings-in-england-and-wales-annual), [LT_4 2026 ODS](https://assets.publishing.service.gov.uk/media/6ae0bfb3779378370fd80a4b/LT_4_Map_data_-_Median_energy_efficiency_rating_2026.ods). Median rating by authority for England and Wales, derived from a deduplicated ten-year certificate sample. Exclude from historical training. File access, sheet structure, exact reference period, licence, counts and code overlap remain to be verified.

## EPC LT 4.1 verified

Owner supplied the MHCLG ODS above. Inspected 26 December 2026 at approximately 19:29 UTC. Exact download timestamp unknown. SHA-256 82d6863cf5cc791f8811a03bb11e4b0dda7b79cdc32319003fdd431bf31e6344. Annual, published 29 October 2026. Contains public sector information licensed under the Open Government Licence v3.0 except where otherwise stated. Source is the Energy Performance Certificates for Buildings Register for England and Wales.

Sheet LT_1_1, header row 4, contains 318 unique authority codes and five complete integer median score columns. All Dwellings ranges from 49 to 77. The April 2016–March 2026 sample retains one latest valid certificate per dwelling. No coverage denominator in this sheet. All codes match 2025 England and Wales gas authorities. Do not extrapolate to Scotland or treat code matches as historical boundary proof.
