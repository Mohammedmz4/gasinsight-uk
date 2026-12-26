# Databricks notebook source
# Run only after deployment approval. No writes or source data required.
spark.sql("SELECT current_catalog() AS catalog, current_schema() AS schema_name").show()
spark.sql("SHOW CATALOGS").show(truncate=False)
