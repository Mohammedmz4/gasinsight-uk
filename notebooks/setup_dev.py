# Databricks notebook source
for layer in ("ops", "bronze", "silver", "gold"):
    spark.sql(f"CREATE SCHEMA IF NOT EXISTS workspace.gasinsight_dev_{layer}")

spark.sql("CREATE VOLUME IF NOT EXISTS workspace.gasinsight_dev_ops.landing")
spark.sql("SHOW VOLUMES IN workspace.gasinsight_dev_ops").show()
