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
