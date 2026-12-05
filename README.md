# Data Engineering Journey

This repository contains my progress, practice work, and assignments from the data engineering bootcamp.

## Progress

| Week | Status | Main focus |
|---|---|---|
| Week 1 | Completed | Command-line analysis of log files and CSV files using Ubuntu/WSL tools |
| Week 2 | Completed | Data engineering coursework and practice assignments |
| Week 3 | Completed | Data engineering coursework and practice assignments |
| Week 4 | Completed | Python sales reporting, clean CSV generation, and JSON reporting |
| Week 5 | Completed | Robust CSV validation, logging, class-based ETL, retry handling, and JSON loading |

## Week 4 work

- Built an item report from raw sales data.
- Created a cleaned CSV output.
- Created a structured JSON report.
- Added directory-aware paths so the scripts run from both the assignment and `week-04` directories.

## Week 5 work

- Completed Level 1: a non-crashing CSV pipeline with validation, exceptions, logging, rejected-row output, and sales summaries.
- Completed Level 2: an ETL design using abstract `Extractor`, `Transformer`, and `Loader` classes with a composed `Pipeline`.
- Completed Level 3: retry behavior with exponential backoff, a `FlakyCsvExtractor`, and a `JsonLoader`.
- Added `.gitignore` rules so generated files under `week-05/output/` are not committed.

## Current status

Weeks 1 through 5 are complete. The repository is ready for the next module and its assignments.
