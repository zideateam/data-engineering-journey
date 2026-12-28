# Step 2 Experiments - Guesses Before Running

These are my predictions. I will add the real output and explanation after
committing this file and running each experiment.

## Experiment 1: The same city twice

**My guess:** I will duplicate the `Dhaka` line in `cities.csv`. The current
report has 1,123 rows, and 511 of those orders belong to Dhaka, so the merge
should produce exactly **1,634 rows**. The total revenue should increase by
Dhaka's revenue, BDT 348,056.75, from BDT 742,843.50 to **BDT 1,090,900.25**.

## Experiment 2: Forget one line

**My guess:** I will remove the line that fills missing managers with
`No manager`. The manager table will omit BDT 64,029.25, so its total should
be **BDT 678,814.25**, instead of the real total BDT 742,843.50. The monthly
table should still include the full total because it does not depend on the
manager label.

## Experiment 3: The wrong clock

**My guess:** I will build the monthly table using UTC instead of Dhaka time.
The total revenue should remain **BDT 742,843.50**, but the monthly buckets
should change for orders close to midnight. For example, `ORD311791` should
move from **May 2026 in UTC** (`2026-05-31 23:20`) to **June 2026 in Dhaka**
(`2026-06-01 05:20`).
