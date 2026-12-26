-- Read-only dashboard smoke check. Every view must expose the latest completed MLflow run.
WITH latest AS (
  SELECT batch_revision FROM workspace.gasinsight_dev_ops.analytics_completed
  ORDER BY completed_at DESC, batch_revision DESC LIMIT 1
), counts AS (
  SELECT 'regional_trends' AS dataset, 264 AS expected_rows, COUNT(*) AS actual_rows,
         MIN(batch_revision) AS first_id, MAX(batch_revision) AS last_id,
         COUNT(batch_revision) AS tagged_rows
  FROM workspace.gasinsight_dev_gold.regional_trends
  UNION ALL
  SELECT 'model_metrics' AS dataset, 24 AS expected_rows, COUNT(*) AS actual_rows,
         MIN(batch_revision) AS first_id, MAX(batch_revision) AS last_id,
         COUNT(batch_revision) AS tagged_rows
  FROM workspace.gasinsight_dev_gold.model_metrics
  UNION ALL
  SELECT 'model_predictions' AS dataset, 2082 AS expected_rows, COUNT(*) AS actual_rows,
         MIN(batch_revision) AS first_id, MAX(batch_revision) AS last_id,
         COUNT(batch_revision) AS tagged_rows
  FROM workspace.gasinsight_dev_gold.model_predictions
  UNION ALL
  SELECT 'change_review' AS dataset, 1388 AS expected_rows, COUNT(*) AS actual_rows,
         MIN(batch_revision) AS first_id, MAX(batch_revision) AS last_id,
         COUNT(batch_revision) AS tagged_rows
  FROM workspace.gasinsight_dev_gold.change_review
  UNION ALL
  SELECT 'threshold_sensitivity' AS dataset, 12 AS expected_rows, COUNT(*) AS actual_rows,
         MIN(batch_revision) AS first_id, MAX(batch_revision) AS last_id,
         COUNT(batch_revision) AS tagged_rows
  FROM workspace.gasinsight_dev_gold.threshold_sensitivity
  UNION ALL
  SELECT 'epc_districts' AS dataset, 318 AS expected_rows, COUNT(*) AS actual_rows,
         MIN(batch_revision) AS first_id, MAX(batch_revision) AS last_id,
         COUNT(batch_revision) AS tagged_rows
  FROM workspace.gasinsight_dev_gold.epc_districts
  UNION ALL
  SELECT 'epc_estimates' AS dataset, 4 AS expected_rows, COUNT(*) AS actual_rows,
         MIN(batch_revision) AS first_id, MAX(batch_revision) AS last_id,
         COUNT(batch_revision) AS tagged_rows
  FROM workspace.gasinsight_dev_gold.epc_estimates
)
SELECT dataset, expected_rows, actual_rows, latest.batch_revision AS mlflow_run_id,
       CASE WHEN actual_rows = expected_rows AND tagged_rows = actual_rows
              AND first_id = latest.batch_revision AND last_id = latest.batch_revision
            THEN 'PASS' ELSE 'FAIL' END AS result
FROM counts LEFT JOIN latest ON 1 = 1
ORDER BY dataset;
