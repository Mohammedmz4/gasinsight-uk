-- Local SQLite Gold, retrospective descriptive analysis of the pinned release.
WITH annual AS (
  SELECT year, sector, areas, zero_meter_areas, meters, gwh, kwh_per_meter,
         LAG(kwh_per_meter) OVER (PARTITION BY sector ORDER BY year) AS prior_kwh,
         FIRST_VALUE(kwh_per_meter) OVER (PARTITION BY sector ORDER BY year) AS base_kwh,
         FIRST_VALUE(gwh) OVER (PARTITION BY sector ORDER BY year) AS base_gwh,
         FIRST_VALUE(meters) OVER (PARTITION BY sector ORDER BY year) AS base_meters
  FROM gold
  WHERE revision = 'f18d355ac9b5d9e991a0cadd588fd28130cb6fab3a2faf9b387bb2e59d1e21fd'
    AND year BETWEEN 2015 AND 2025
)
SELECT year, sector, areas, zero_meter_areas, meters, ROUND(gwh, 2) AS gwh,
       ROUND(kwh_per_meter, 2) AS kwh_per_meter,
       ROUND(100.0 * (kwh_per_meter / NULLIF(prior_kwh, 0) - 1), 2) AS yoy_pct,
       ROUND(100.0 * (kwh_per_meter / base_kwh - 1), 2) AS per_meter_since_2015_pct,
       ROUND(100.0 * (gwh / base_gwh - 1), 2) AS gwh_since_2015_pct,
       ROUND(100.0 * meters / base_meters - 100, 2) AS meters_since_2015_pct
FROM annual ORDER BY sector, year;
