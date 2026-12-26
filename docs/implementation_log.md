# Implementation log

## 26 December 2026

Phase 0. Checked directory, handoff hashes, git status, uname, Python and CLI versions. Linux x86_64, Python 3.13.5, Git 2.56.1, gh 2.108.0. No Databricks CLI, default profile file or Databricks environment variables detected. Ran git init -b main and python3 -m venv .venv. Added package config, ignores, README and fixture. Existing handoff left local via .git/info/exclude. Used command-local Codex identity because Git identity was unset. Private gh repo create attempt failed on connectivity. No push.

Phase 1. Resolved official asset via GOV.UK. curl and Python download failed DNS. Built ingestion/desnz.py and tests/test_desnz.py, source register and discovery report. Ran README offline tests with seven passes, no failures. Ran module twice on ignored data/preview.csv, 408 rows then unchanged. Download tests use simulated responses. pip could not resolve packages, so Pytest, Ruff and editable installation remain unverified. No ONS file or workspace run.

Next obtain original export, reconcile full profile and geography vintages, then implement Bronze raw records with provenance and Silver typed sector rows with quarantine and reconciliation gates.

## 26 December 2026 — full manual release

Ran python -m gasinsight.ingestion.desnz ~/Downloads/gas_LA_stacked_2005-2025.csv. UTF-8 failed on Ynys Môn. Added a Windows-1252 fallback, original-byte preservation test and decimal sector reconciliation in desnz.py and test_desnz.py. Updated source register and discovery. Repeated the command twice after the fix, producing landed then unchanged for the same 7,773 rows. python -m unittest discover -s tests passed 9/9. Next verify ONS vintages and implement Bronze/Silver with revision-aware keys.
