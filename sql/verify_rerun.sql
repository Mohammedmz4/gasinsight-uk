-- Compare row counts by source revision so later releases remain separate.
SELECT revision, 'Bronze' AS layer, COUNT(*) AS row_count
FROM workspace.gasinsight_dev_bronze.gas_raw GROUP BY revision
UNION ALL
SELECT revision, 'Silver', COUNT(*)
FROM workspace.gasinsight_dev_silver.gas_area_year GROUP BY revision
UNION ALL
SELECT revision, 'Gold', COUNT(*)
FROM workspace.gasinsight_dev_gold.gas_year_sector GROUP BY revision;

SELECT revision, source_rows, COUNT(*) AS entries, COUNT(DISTINCT run_id) AS distinct_runs
FROM workspace.gasinsight_dev_ops.ingestion_manifest
GROUP BY revision, source_rows;
