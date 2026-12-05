#!/usr/bin/env python3
"""Module 5 Levels 2 and 3: class-based ETL pipeline."""

import csv
import json
import os
import time
from abc import ABC, abstractmethod

from robust_report import (
    COLUMNS,
    OUTDIR,
    PATH,
    BadRecordError,
    log,
    parse_row,
)


class Extractor(ABC):
    """Contract for reading source data."""

    def __init__(self, source):
        self.source = source
        self.rows_read = 0

    @abstractmethod
    def extract(self):
        """Return a list of ``(line_no, row)`` pairs."""


class Transformer(ABC):
    """Contract for validating and transforming extracted rows."""

    def __init__(self):
        self.rejected = []

    @abstractmethod
    def transform(self, rows):
        """Return accepted records."""


class Loader(ABC):
    """Contract for writing transformed data."""

    def __init__(self, target):
        self.target = target
        self.rows_written = 0

    @abstractmethod
    def load(self, records):
        """Write records and return the number written."""


class CsvExtractor(Extractor):
    """Extract data rows from a CSV file, excluding its header."""

    def extract(self):
        with open(self.source, encoding="utf-8", newline="") as fh:
            rows = list(csv.reader(fh))
        data_rows = rows[1:]
        self.rows_read = len(data_rows)
        return list(enumerate(data_rows, start=2))


class WeekTransformer(Transformer):
    """Apply the Module 5 row rules and retain rejection metadata."""

    def __init__(self):
        super().__init__()
        self.seen_ids = set()

    def transform(self, rows):
        records = []
        for line_no, row in rows:
            try:
                record = parse_row(row, self.seen_ids)
            except BadRecordError as exc:
                error_type = type(exc).__name__
                reason = str(exc)
                self.rejected.append((line_no, error_type, reason))
                log.error(
                    "Line %s rejected - %s: %s",
                    line_no,
                    error_type,
                    reason,
                )
            else:
                records.append(record)
                self.seen_ids.add(record["order_id"])
        return records


class CsvLoader(Loader):
    """Write accepted records to a clean CSV."""

    def load(self, records):
        os.makedirs(os.path.dirname(self.target), exist_ok=True)
        with open(self.target, "w", encoding="utf-8", newline="") as fh:
            writer = csv.DictWriter(fh, fieldnames=COLUMNS)
            writer.writeheader()
            writer.writerows(records)
        self.rows_written = len(records)
        return self.rows_written


class RejectLoader(Loader):
    """Write rejected row metadata to CSV."""

    def load(self, rejected):
        os.makedirs(os.path.dirname(self.target), exist_ok=True)
        with open(self.target, "w", encoding="utf-8", newline="") as fh:
            writer = csv.writer(fh)
            writer.writerow(["line_no", "error_type", "reason"])
            writer.writerows(rejected)
        self.rows_written = len(rejected)
        return self.rows_written


class Pipeline:
    """Compose one extractor, transformer, and one or more loaders."""

    def __init__(self, extractor, transformer, loaders, reject_loader):
        self.extractor = extractor
        self.transformer = transformer
        self.loaders = loaders
        self.reject_loader = reject_loader

    def run(self):
        rows = self.extractor.extract()
        records = self.transformer.transform(rows)
        for loader in self.loaders:
            loader.load(records)
        self.reject_loader.load(self.transformer.rejected)
        return records


def print_summary(records, rejected, title):
    """Print shared validation totals for Level 2 and Level 3."""
    totals = {}
    for record in records:
        if record["status"] != "cancelled":
            payment = record["payment"]
            totals[payment] = totals.get(payment, 0.0) + record["amount"]
    totals = {payment: round(total, 2) for payment, total in totals.items()}
    grand = round(sum(totals.values()), 2)
    cancelled = sum(record["status"] == "cancelled" for record in records)
    total_rows = len(records) + len(rejected)
    failure_rate = len(rejected) / total_rows * 100 if total_rows else 0.0

    print("=" * 60)
    print(f"  {title}")
    print("=" * 60)
    print(f"  Total rows     : {total_rows}")
    print(f"  Good rows      : {len(records)}  (of which cancelled: {cancelled})")
    print(f"  Rejected rows  : {len(rejected)}")
    print(f"  Sales amount   : Tk {grand:.2f}   (cancelled not counted)")
    print()
    print("  Failure rate   : "
          f"{failure_rate:.1f}%  (limit 5%) -> "
          f"{'ABOVE LIMIT - check before publishing' if failure_rate > 5 else 'within limit'}")
    print("=" * 60)


def level_2():
    """Build and run the class-based Level 2 pipeline."""
    pipeline = Pipeline(
        extractor=CsvExtractor(PATH),
        transformer=WeekTransformer(),
        loaders=[CsvLoader(os.path.join(OUTDIR, "orders_week3_clean.csv"))],
        reject_loader=RejectLoader(os.path.join(OUTDIR, "rejected.csv")),
    )
    records = pipeline.run()
    print_summary(records, pipeline.transformer.rejected, "Level 2 - same job, built from classes")
    return records


class TransientError(Exception):
    """A temporary source failure that can be retried."""


class FlakyCsvExtractor(CsvExtractor):
    """Fail twice, then behave exactly like CsvExtractor."""

    def __init__(self, source):
        super().__init__(source)
        self.attempts = 0

    def extract(self):
        self.attempts += 1
        if self.attempts <= 2:
            raise TransientError("network drive not available")
        return super().extract()


class RetryingExtractor(Extractor):
    """Add exponential-backoff retry behavior around another extractor."""

    def __init__(self, inner, max_attempts=4):
        super().__init__(inner.source)
        self.inner = inner
        self.max_attempts = max_attempts
        self.attempts = 0

    def extract(self):
        for attempt in range(1, self.max_attempts + 1):
            self.attempts = attempt
            try:
                rows = self.inner.extract()
            except TransientError as exc:
                if attempt == self.max_attempts:
                    raise
                delay = 0.1 * (2 ** (attempt - 1))
                log.warning(
                    "Attempt %s failed (%s) - retrying in %.1f s",
                    attempt,
                    exc,
                    delay,
                )
                time.sleep(delay)
            else:
                self.rows_read = self.inner.rows_read
                return rows
        raise RuntimeError("retry loop ended unexpectedly")


class JsonLoader(Loader):
    """Write accepted records as readable UTF-8 JSON."""

    def load(self, records):
        os.makedirs(os.path.dirname(self.target), exist_ok=True)
        with open(self.target, "w", encoding="utf-8") as fh:
            json.dump(records, fh, ensure_ascii=False, indent=2)
        self.rows_written = len(records)
        return self.rows_written


def level_3():
    """Run the unchanged pipeline with retrying input and two loaders."""
    flaky = FlakyCsvExtractor(PATH)
    retrying = RetryingExtractor(flaky)
    pipeline = Pipeline(
        extractor=retrying,
        transformer=WeekTransformer(),
        loaders=[
            CsvLoader(os.path.join(OUTDIR, "orders_week3_clean.csv")),
            JsonLoader(os.path.join(OUTDIR, "orders_week3_clean.json")),
        ],
        reject_loader=RejectLoader(os.path.join(OUTDIR, "rejected.csv")),
    )
    records = pipeline.run()
    print(f"  Level 3: {retrying.rows_read} rows read after {retrying.attempts} attempts, {len(records)} good rows")
    for loader in pipeline.loaders:
        print(f"  {loader.__class__.__name__:<13} {loader.rows_written} rows -> {loader.target}")
    return records


if __name__ == "__main__":
    level_3()
