# Databricks notebook source
# MAGIC %pip install scikit-learn==1.7.1

# COMMAND ----------

dbutils.library.restartPython()

# COMMAND ----------

import sys
from pathlib import Path

sys.path.insert(0, str(Path.cwd().parent / "src"))
from gasinsight.analytics import run  # noqa: E402

run(spark, dbutils.widgets.get("git_commit"))
