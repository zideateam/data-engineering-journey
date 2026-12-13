#!/usr/bin/env python3
"""Level 1 reporting CLI for the Module 6 sales exercise."""

import argparse
import csv
import io
import json
import logging
import os
import sys
from datetime import date

import yaml
from dotenv import load_dotenv

VERSION = "0.1.0"


def default_source() -> str:
    """Find the bundled Module 6 CSV when --source is not supplied."""
    script_dir = os.path.dirname(os.path.abspath(__file__))
    candidates = (
        os.path.join(os.getcwd(), "module-06", "data", "sales_week3.csv"),
        os.path.join(script_dir, "data", "sales_week3.csv"),
        os.path.join(os.path.dirname(os.path.dirname(script_dir)),
                     "de-bootcamp", "ostad-de-bootcamp", "module-06",
                     "data", "sales_week3.csv"),
    )
    return next((path for path in candidates if os.path.exists(path)), candidates[-1])


DEFAULT_SOURCE = default_source()
DEFAULTS = {
    "source": DEFAULT_SOURCE,
    "top": 5,
    "by": "revenue",
    "group": "item",
}
COLUMNS = [
    "order_id", "order_date", "customer_name", "item_name",
    "quantity", "amount", "payment", "status",
]
GROUP_COLUMN = {
    "item": "item_name",
    "customer": "customer_name",
    "payment": "payment",
}

log = logging.getLogger("report")


class BadRecordError(Exception):
    """Raised when a CSV row cannot be used."""


def setup_logging(level_name: str) -> None:
    """Send validation errors to stderr using the assignment's format."""
    log.setLevel(logging.DEBUG)
    log.handlers.clear()
    handler = logging.StreamHandler()
    handler.setLevel(getattr(logging, level_name))
    handler.setFormatter(logging.Formatter("   %(levelname)-8s %(message)s"))
    log.addHandler(handler)


def parse_row(row: list[str]) -> dict:
    """Validate and convert one CSV data row."""
    if len(row) != len(COLUMNS):
        raise BadRecordError(f"expected {len(COLUMNS)} fields, got {len(row)}")

    record = {name: value.strip() for name, value in zip(COLUMNS, row)}
    if not record["order_id"]:
        raise BadRecordError("order_id is empty")

    try:
        date.fromisoformat(record["order_date"])
    except ValueError as exc:
        raise BadRecordError(f"bad date: {record['order_date']!r}") from exc

    try:
        record["quantity"] = int(record["quantity"])
    except ValueError as exc:
        raise BadRecordError(
            f"quantity is not a number: {record['quantity']!r}"
        ) from exc
    if record["quantity"] <= 0:
        raise BadRecordError(
            f"quantity is zero or negative: {record['quantity']}"
        )

    try:
        record["amount"] = float(record["amount"])
    except ValueError as exc:
        raise BadRecordError(
            f"amount is not a number: {record['amount']!r}"
        ) from exc
    return record


def read_rows(path: str, include_cancelled: bool = False):
    """Return valid rows, dropped count, and cancelled count."""
    kept = []
    dropped = 0
    cancelled = 0
    with open(path, encoding="utf-8", newline="") as handle:
        reader = csv.reader(handle)
        next(reader, None)  # header
        for line_no, row in enumerate(reader, start=2):
            try:
                record = parse_row(row)
            except BadRecordError as exc:
                dropped += 1
                log.error("line %d dropped — %s", line_no, exc)
                continue
            else:
                if record["status"].lower() == "cancelled":
                    cancelled += 1
                    if not include_cancelled:
                        continue
                kept.append(record)
    return kept, dropped, cancelled


def rank(records: list[dict], group: str, by: str, top: int):
    """Aggregate the CSV amount (revenue) or quantity by a group."""
    column = GROUP_COLUMN[group]
    totals = {}
    for record in records:
        key = record[column]
        value = record["amount"] if by == "revenue" else record["quantity"]
        totals[key] = totals.get(key, 0) + value
    pairs = [(key, round(value, 2) if by == "revenue" else value)
             for key, value in totals.items()]
    pairs.sort(key=lambda pair: (-pair[1], pair[0]))
    return pairs[:top]


def as_table(pairs, group: str, by: str) -> str:
    lines = [f"{'rank':>4}  {group:<22}{by:>9}"]
    for index, (name, value) in enumerate(pairs, start=1):
        cell = f"{value:>9.2f}" if by == "revenue" else f"{value:>9d}"
        lines.append(f"{index:>4}  {name:<22}{cell}")
    return "\n".join(lines)


def as_json(pairs, group: str, by: str) -> str:
    """Render ranked rows as a JSON document."""
    rows = [
        {"rank": index, group: name, by: value}
        for index, (name, value) in enumerate(pairs, start=1)
    ]
    return json.dumps({"group": group, "by": by, "rows": rows}, indent=2)


def as_csv(pairs, group: str, by: str) -> str:
    """Render ranked rows as CSV text with a header."""
    buffer = io.StringIO()
    writer = csv.writer(buffer, lineterminator="\n")
    writer.writerow(["rank", group, by])
    for index, (name, value) in enumerate(pairs, start=1):
        writer.writerow([index, name, value])
    return buffer.getvalue()


RENDER = {"table": as_table, "json": as_json, "csv": as_csv}


def mask(secret: str | None) -> str:
    """Mask a secret while leaving only a safe prefix and suffix visible."""
    if not secret:
        return "(not set)"
    if len(secret) <= 11:
        return "*" * len(secret)
    return secret[:7] + "..." + secret[-4:]


def load_yaml(path: str) -> dict:
    """Load only known settings from YAML, safely and optionally."""
    if not os.path.exists(path):
        return {}
    with open(path, encoding="utf-8") as handle:
        values = yaml.safe_load(handle) or {}
    if not isinstance(values, dict):
        raise ValueError("config.yaml must contain a mapping")
    return {key: values[key] for key in DEFAULTS if key in values}


def load_env(path: str) -> None:
    """Load .env without overriding variables already in the environment."""
    load_dotenv(path, override=False)


def resolve_settings(args) -> tuple[dict, dict]:
    """Merge defaults, YAML, environment, then CLI values."""
    script_dir = os.path.dirname(os.path.abspath(__file__))
    config_path = args.config
    if not os.path.isabs(config_path):
        config_path = os.path.join(os.getcwd(), config_path)
        if not os.path.exists(config_path):
            config_path = os.path.join(script_dir, "config.yaml")

    load_env(os.path.join(script_dir, ".env"))
    settings = dict(DEFAULTS)
    origin = {key: "default" for key in settings}

    for key, value in load_yaml(config_path).items():
        settings[key] = value
        origin[key] = "config.yaml"

    env_names = {
        "source": "REPORT_SOURCE",
        "top": "REPORT_TOP",
        "by": "REPORT_BY",
        "group": "REPORT_GROUP",
    }
    for key, env_name in env_names.items():
        if os.getenv(env_name) is not None:
            settings[key] = os.getenv(env_name)
            origin[key] = f"env ({env_name})"

    for key in env_names:
        value = getattr(args, key)
        if value is not None:
            settings[key] = value
            origin[key] = "command line"

    try:
        settings["top"] = int(settings["top"])
    except (TypeError, ValueError) as exc:
        raise ValueError("top must be an integer") from exc
    if settings["top"] < 1:
        raise ValueError("top must be at least 1")
    if settings["by"] not in ("revenue", "quantity"):
        raise ValueError("by must be revenue or quantity")
    if settings["group"] not in GROUP_COLUMN:
        raise ValueError("group must be item, customer, or payment")

    if (settings["source"] == "module-06/data/sales_week3.csv"
            and not os.path.exists(settings["source"])):
        settings["source"] = DEFAULT_SOURCE
    for key in settings:
        log.debug("setting %-6s = %s (%s)", key, settings[key], origin[key])
    log.debug("API key: %s", mask(os.getenv("THELAGARI_API_KEY")))
    return settings, origin


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="report.py",
        description="Rank ThelaGari sales by revenue or quantity.",
    )
    parser.add_argument("--source",
                        help="CSV file to read")
    parser.add_argument("--top", type=int,
                        help="number of ranked rows to show")
    parser.add_argument("--by", choices=["revenue", "quantity"],
                        help="metric used for ranking")
    parser.add_argument("--group", choices=["item", "customer", "payment"],
                        help="field used for grouping")
    parser.add_argument("--config", default="week-06/config.yaml",
                        help="YAML configuration file")
    parser.add_argument("--format", choices=["table", "json", "csv"],
                        default="table", help="output format")
    parser.add_argument("--out", help="write ranked data to this file")
    parser.add_argument("--include-cancelled", action="store_true",
                        help="include cancelled orders in counts and totals")
    parser.add_argument("--log-level", choices=["DEBUG", "INFO", "WARNING", "ERROR"],
                        default="WARNING", help="how much to show on screen")
    parser.add_argument("--version", action="version", version="ThelaGari report " + VERSION)
    return parser


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)
    setup_logging(args.log_level)
    try:
        settings, _ = resolve_settings(args)
    except ValueError as exc:
        print("settings error: " + str(exc), file=sys.stderr)
        return 2
    if not os.path.exists(settings["source"]):
        print("source file not found: " + settings["source"], file=sys.stderr)
        return 2

    records, dropped, cancelled = read_rows(settings["source"], args.include_cancelled)
    pairs = rank(records, settings["group"], settings["by"], settings["top"])
    rendered = RENDER[args.format](pairs, settings["group"], settings["by"])
    if args.out:
        try:
            with open(args.out, "w", encoding="utf-8", newline="") as handle:
                handle.write(rendered)
        except OSError as exc:
            print(f"output file error: {exc}", file=sys.stderr)
            return 2
    else:
        print(rendered, end="" if rendered.endswith("\n") else "\n")
    total = sum(record["amount"] for record in records)
    print(f"{len(records)} rows counted · {dropped} dropped · "
          f"{cancelled} cancelled · total BDT {total:.2f}")
    return 1 if dropped else 0


if __name__ == "__main__":
    raise SystemExit(main())
