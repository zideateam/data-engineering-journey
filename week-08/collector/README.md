# Module 8 Step 1 - My Data Collector

My mobile-number digit is **1**, so my month is **January 2026** and my book
category is **Mystery**.

## Run from a fresh clone

```bash
cd ~/data-engineering-journey/week-08/collector
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python quakes.py
python books.py
duckdb < queries.sql
```

The earthquake collector asks the USGS count endpoint first, downloads pages
of 50 events, keeps the required columns, and writes one Parquet file per UTC
day under data/quakes/. The book collector scrapes the Mystery category from
books.toscrape.com, waits one second between pages, and writes data/books.parquet.

## Step 1 results

Earthquake collector output:

```text
expected: 179
saved:    179
```

Book collector output:

```text
expected:     32
saved:        32
```

DuckDB query results:

```text
Strongest earthquake:
id          us7000rm3k
time        2026-01-02 13:58:15.741+00:00
magnitude   6.5
place       0 km W of San Marcos, Mexico

Busiest UTC day:
2026-01-28    21 earthquakes

Average price by rating:
rating  average_price  book_count
1       20.84          7
2       32.26          5
3       30.03          8
4       43.74          7
5       32.27          5
```

The earthquake Parquet schema stores time as timestamp with UTC timezone, and
queries.sql sets DuckDB's session timezone to UTC so the displayed day is not
silently converted to the local timezone.

## Files

- quakes.py: USGS API pagination and daily Parquet writer
- books.py: category pagination, HTML parsing, and book Parquet writer
- queries.sql: the three required DuckDB questions
- data/: generated Parquet files

## Step 3 decision: incomplete API collection

I chose to save an incomplete collection in `data/quakes_incomplete/` and write
a warning when the API count and saved count do not match. This keeps the
partial data available for a person to inspect while preventing it from being
confused with the complete `data/quakes/` dataset. This choice would be bad if
the review queue were never monitored, because incomplete data could remain
unused and the business report would still need a separate completion check.

The deliberate test skips the final API page:

```bash
python quakes.py --skip-last-page
```

Test output:

```text
expected: 179
saved:    150
WARNING: incomplete collection; saved data was written to data/quakes_incomplete for human review
```

## AI note

I asked AI to explain the assignment requirements, help reason about API
pagination, and check the Parquet row counts. I changed the implementation so
an incomplete collection goes to a separate review folder instead of being
treated as a complete dataset. I still want more practice designing retry and
monitoring policies for a real overnight pipeline.
