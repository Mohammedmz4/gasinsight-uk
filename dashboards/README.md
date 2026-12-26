# GasInsight UK • Databricks AI/BI draft

The importable file is gasinsight.lvdash.json. It contains queries and representative public district coordinates. It requires the development Gold views, geography table and operations manifests. Keep it private during review.

After owner approval, import the file into AI/BI Dashboards as a draft and select an existing authorised SQL warehouse. Do not publish or embed credentials. Run sql/verify_analytics.sql with the same identity and check all seven results pass. Refresh the draft and inspect the following.

1. Demand overview. Expect 286.36 domestic TWh, 24,750,818 meters and 11,570 kWh per meter for 2025. Year selection applies to the trend and annual table. KPIs stay fixed at 2025. The regional chart uses its own sector selection.
2. Districts. Choose one sector and clear district selection for 350 districts. Three have no meters and a null ratio. Mark positions are representative points calculated from the widest of 15 sampled interior spans on the largest polygon, never individual addresses. Preserve the ONS and OS attribution.
3. Energy efficiency. The scatter uses 317 matched areas with meters. Regional filtering does not refit the four regressions. Show the limitations in docs/epc_analysis.md when presenting.
4. Forecast evaluation. Pooled domestic MAE should round to 1524.5 for carry-forward. Select a fold to inspect year-specific results. These are revised-snapshot development comparisons.
5. Review and refresh. Expect six review cases in the pinned release. Check the latest completed batch ID against MLflow. Job failures require the Jobs UI.

Rebuild with PYTHONPATH=src .venv/bin/python -m gasinsight.dashboard after staging the ONS snapshots. Run PYTHONPATH=src .venv/bin/python scripts/check_dashboard.py after the local analysis commands. This uses SQLite with local outputs and synthetic operational metadata. It does not test warehouse execution, map rendering or UI interactions.
