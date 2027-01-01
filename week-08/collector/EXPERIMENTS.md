# Module 8 Step 2 Experiments

These predictions are written before running the experiments, as required by
the assignment.

## Experiment 1: invalid question and an empty answer

### My guess

For the first request, using `starttime=2026-13-01` is an invalid date, so I
expect the USGS API to return HTTP **400 Bad Request**. The code should not
retry because the request itself is invalid; retrying the same request will not
fix it.

For the second request, using January 2026 with `minmagnitude=9.5` is a valid
question, but I expect no earthquakes to match. I expect HTTP **200 OK** with
an empty result, not an error. The code should not retry an empty but valid
answer; it should treat zero matching events as a legitimate result.

### Real output

```text
invalid-month status: 400
invalid-month body: Error 400: Bad Request
Bad starttime value "2026-13-01". Valid values are ISO-8601 timestamps.

high-magnitude status: 200
high-magnitude events: 0
```

### Why

The result matched my guess: the invalid month produced a 400 response because
the API rejected the malformed date before searching. The 9.5 magnitude query
was valid and returned 200 with zero events, so retrying either request would
not change the outcome; one has a permanent input error and the other is a
valid empty answer.

## Experiment 2: run quakes.py twice

### My guess

I expect the total number of rows to stay at **179**, not double to 358. The
collector writes each UTC day to the same path, such as
`data/quakes/year=2026/month=01/day=05/quakes.parquet`, so the second run should
overwrite each existing daily file. The line that decides this behavior is
`daily.to_parquet(folder / "quakes.parquet", index=False)`; it writes a fresh
file rather than appending rows.

### Real output

```text
First run:
expected: 179
saved:    179
Second run:
expected: 179
saved:    179
Parquet files after second run: 31
Rows after second run: 179
```

### Why

The result matched my guess because each daily output uses the same Parquet
filename and pandas writes a new file there on the second run. The second run
therefore replaces the 31 daily files instead of appending another 179 rows,
so DuckDB still counts exactly 179 rows.

## Experiment 3: the website changes

### My guess

I will save page 1 as `page.html` and replace every `price_color` class with
`price_new`. The parser currently searches for `.price_color`, so it will not
find a price element; I expect an **AttributeError** when it calls
`get_text()` on `None`, rather than empty prices or a smaller book list. This
is not a good way to fail because the error is technical and unclear; a safer
parser should raise a clear validation message when the expected price field
is missing.

### Real output

```text
price_color replacements: 20
parser error type: AttributeError
parser error: 'NoneType' object has no attribute 'get_text'
original page restored: True
```

### Why

The result matched my guess: after the class name changed, the selector
`.price_color` returned `None`, and calling `get_text()` caused an
`AttributeError`. This is not a good failure mode because it exposes an
implementation detail instead of explaining that the website structure has
changed; a production parser should detect the missing selector and raise a
clear message.
