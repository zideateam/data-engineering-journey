# Step 2 Experiments - Guesses Before Running

The guesses were committed before the experiments, as required. The real
outputs and explanations are added after each experiment is run.

## Experiment 1: The same city twice

**My guess:** I will duplicate the `Dhaka` line in `cities.csv`. The current
report has 1,123 rows, and 511 of those orders belong to Dhaka, so the merge
should produce exactly **1,634 rows**. The total revenue should increase by
Dhaka's revenue, BDT 348,056.75, from BDT 742,843.50 to **BDT 1,090,900.25**.

**Real output:**

```text
Baseline rows: 1123
Experiment rows: 1634
Rows added: 511
Baseline revenue: BDT 742,843.50
Experiment revenue: BDT 1,090,900.25
Revenue added: BDT 348,056.75
```

**Why:** The result matched my guess because a duplicated Dhaka manager row
creates two matches for every one of the 511 Dhaka orders during the left
merge. Therefore, those Dhaka amounts are counted twice, adding exactly the
original Dhaka revenue to both the row count and total revenue. I restored the
original `cities.csv` after the experiment.

## Experiment 2: Forget one line

**My guess:** I will remove the line that fills missing managers with
`No manager`. The manager table will omit BDT 64,029.25, so its total should
be **BDT 678,814.25**, instead of the real total BDT 742,843.50. The monthly
table should still include the full total because it does not depend on the
manager label.

**Real output:**

```text
   manager  revenue_bdt
      Arif    348056.75
    Nabila    138965.50
     Tamim     80804.25
    Farhan     60316.00
      Rima     50671.75
Monthly total: BDT 742,843.50
Manager total without No manager: BDT 678,814.25
Missing revenue: BDT 64,029.25
Rows with missing manager: 114
```

**Why:** The manager total was not the same because `groupby` drops rows whose
manager is missing by default. The 114 orders without a city-manager match
were excluded from the manager table, so exactly BDT 64,029.25 disappeared;
the monthly total stayed complete because it does not use the manager column.

## Experiment 3: The wrong clock

**My guess:** I will build the monthly table using UTC instead of Dhaka time.
The total revenue should remain **BDT 742,843.50**, but the monthly buckets
should change for orders close to midnight. For example, `ORD311791` should
move from **May 2026 in UTC** (`2026-05-31 23:20`) to **June 2026 in Dhaka**
(`2026-06-01 05:20`).

**Real output:**

```text
UTC total: BDT 742,843.50
Dhaka total: BDT 742,843.50
Orders moving month: 13
Example order: ORD311791
UTC time: 2026-05-31 23:20:00+00:00
Dhaka time: 2026-06-01 05:20:00+06:00
UTC month: 2026-05
Dhaka month: 2026-06
```

**Why:** The result matched my guess because changing a timezone changes the
month bucket but never changes the order amount, so both totals stayed at BDT
742,843.50. Thirteen orders were close enough to UTC month-end to move into
the next Dhaka month; `ORD311791` is one example that moves from May to June.
