# Databricks notebook source
import sys
from pathlib import Path

sys.path.insert(0, str(Path.cwd().parent / "src"))
from gasinsight.geography import run  # noqa: E402

run(spark)
