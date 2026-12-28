# Module 7 - My City Report

**My mobile-number digit:** `1`  
**City left out of `cities.csv`:** `Barishal`

## Step 3 decision

I chose to stop with a clear message when a city appears more than once with
different managers. Manager ownership is ambiguous in that situation, and
silently choosing one manager or combining names could assign revenue
incorrectly. Stopping makes the source-data problem visible before the merge,
so the cities file can be corrected. This choice could be inconvenient if
duplicate rows are intentional historical assignments, because valid data
would be blocked until a separate ownership rule is agreed.

The test file `cities_test_duplicate.csv` contains Dhaka twice. The notebook
stops its validation with a clear message:

```text
Test result: stopped with clear message - Duplicate city managers found: Dhaka
```

## AI note

I asked AI to help explain the pandas merge and groupby behavior and to check
the arithmetic in the three experiments. I changed the generated work when it
used the wrong folder spelling and verified the results against my own data.
I still want more practice running notebooks from a clean environment without
pre-saved outputs.
