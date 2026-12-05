#!/usr/bin/env python3
"""Level 1 robust CSV pipeline for Module 5."""

import csv
import logging
import os
from datetime import date


SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(SCRIPT_DIR, "sales_week3_dirty.csv")
OUTDIR = os.path.join(SCRIPT_DIR, "output")

COLUMNS = [
    "order_id",
    "order_date",
    "customer_name",
    "item_name",
    "quantity",
    "amount",
    "payment",
    "status",
]
PAYMENTS = {"bkash", "nagad", "rocket", "card", "cash on delivery"}


class BadRecordError(Exception):
    """Base exception for a row that cannot be accepted."""


class MissingFieldError(BadRecordError):
    """A required field is missing or the row has the wrong width."""


class BadValueError(BadRecordError):
    """A field exists but contains an invalid value."""


class DuplicateOrderError(BadRecordError):
    """An order ID has already been accepted earlier in the file."""


def setup_logging():
    """Create one DEBUG file handler and one WARNING console handler."""
    os.makedirs(OUTDIR, exist_ok=True)
    logger = logging.getLogger("module5.robust_report")
    logger.setLevel(logging.DEBUG)
    logger.handlers.clear()
    logger.propagate = False

    formatter = logging.Formatter("%(levelname)8s  %(message)s")

    file_handler = logging.FileHandler(
        os.path.join(OUTDIR, "pipeline.log"), encoding="utf-8"
    )
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(formatter)

    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.WARNING)
    console_handler.setFormatter(formatter)

    logger.addHandler(file_handler)
    logger.addHandler(console_handler)
    return logger


log = setup_logging()


def parse_row(row, seen_ids):
    """Validate one CSV row and return a typed record."""
    if len(row) != 8:
        raise MissingFieldError(f"expected 8 columns, got {len(row)}")

    order_id = row[0].strip()
    customer_name = row[2].strip()
    if not order_id:
        raise MissingFieldError("order_id is empty")
    if not customer_name:
        raise MissingFieldError("customer_name is empty")
    if order_id in seen_ids:
        raise DuplicateOrderError(f"order_id {order_id} appears twice")

    order_date = row[1].strip()
    try:
        date.fromisoformat(order_date)
    except ValueError as exc:
        raise BadValueError(f"bad date: '{order_date}'") from exc

    quantity_text = row[4].strip()
    try:
        quantity = int(quantity_text)
    except ValueError as exc:
        raise BadValueError(
            f"quantity is not a whole number: '{quantity_text}'"
        ) from exc
    if quantity <= 0:
        raise BadValueError(f"quantity is zero or negative: {quantity}")

    amount_text = row[5].strip()
    try:
        amount = float(amount_text)
    except ValueError as exc:
        raise BadValueError(f"amount is not a number: '{amount_text}'") from exc

    payment = row[6].strip().lower()
    if payment not in PAYMENTS:
        raise BadValueError(f"unknown payment method: '{payment}'")

    return {
        "order_id": order_id,
        "order_date": order_date,
        "customer_name": customer_name,
        "item_name": row[3].strip(),
        "quantity": quantity,
        "amount": amount,
        "payment": payment,
        "status": row[7].strip().lower(),
    }


def write_rejected(rows):
    """Write rejected row metadata, replacing the previous run's file."""
    path = os.path.join(OUTDIR, "rejected.csv")
    with open(path, "w", encoding="utf-8", newline="") as fh:
        writer = csv.writer(fh)
        writer.writerow(["line_no", "error_type", "reason"])
        writer.writerows(rows)


def level_1():
    """Run the non-crashing Level 1 validation and reporting pipeline."""
    with open(PATH, encoding="utf-8", newline="") as fh:
        rows = list(csv.reader(fh))

    data_rows = rows[1:]
    records = []
    rejected = []
    seen_ids = set()

    for line_no, row in enumerate(data_rows, start=2):
        try:
            record = parse_row(row, seen_ids)
        except BadRecordError as exc:
            error_type = type(exc).__name__
            reason = str(exc)
            rejected.append((line_no, error_type, reason))
            log.error("Line %s rejected - %s: %s", line_no, error_type, reason)
        else:
            records.append(record)
            seen_ids.add(record["order_id"])

    write_rejected(rejected)

    totals = {}
    for record in records:
        if record["status"] != "cancelled":
            payment = record["payment"]
            totals[payment] = totals.get(payment, 0.0) + record["amount"]
    totals = {payment: round(total, 2) for payment, total in totals.items()}
    grand = round(sum(totals.values()), 2)
    cancelled = sum(record["status"] == "cancelled" for record in records)
    failure_rate = (len(rejected) / len(data_rows) * 100) if data_rows else 0.0

    print("=" * 60)
    print("  Level 1 - ThelaGari week 3")
    print("=" * 60)
    print(f"  Total rows     : {len(data_rows)}")
    print(f"  Good rows      : {len(records)}  (of which cancelled: {cancelled})")
    print(f"  Rejected rows  : {len(rejected)}")
    print(f"  Sales amount   : Tk {grand:.2f}   (cancelled not counted)")
    print()
    print("  Rejected")
    for line_no, error_type, reason in rejected:
        print(f"    line {line_no:>3}  {error_type:<20} {reason}")
    print()
    print("  Sales by payment")
    for payment in sorted(totals):
        print(f"    {payment:<18} Tk {totals[payment]:.2f}")
    print()
    limit_text = "ABOVE LIMIT - check before publishing" if failure_rate > 5 else "within limit"
    print(
        f"  Failure rate   : {failure_rate:.1f}%  (limit 5%) -> {limit_text}"
    )
    print("=" * 60)
    if failure_rate > 5:
        log.warning(
            "Failure rate %.1f%% is above the 5%% limit - check before publishing",
            failure_rate,
        )
    return records, rejected, grand


if __name__ == "__main__":
    level_1()
