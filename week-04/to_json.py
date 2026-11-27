#!/usr/bin/env python3
"""Level 3 JSON report for data-engineering-journey/week-04."""

import json
import os

import sales_tools


SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.abspath(
    os.path.join(
        SCRIPT_DIR,
        "..",
        "ostad-de-bootcamp",
        "module-04",
        "data",
        "raw_sales_week2.txt",
    )
)
OUTDIR = os.path.join(SCRIPT_DIR, "output")


def parse_record(raw):
    parts = raw.split(";")
    return {
        "order_id": sales_tools.clean_id(parts[0]),
        "order_date": parts[1].strip(),
        "customer_name": sales_tools.clean_name(parts[2]),
        "item_name": parts[3].strip(),
        "quantity": int(parts[4].strip()),
        "amount": sales_tools.clean_amount(parts[5]),
        "payment": parts[6].strip().lower(),
        "status": parts[7].strip().lower(),
    }


def load_records():
    records = []
    cancelled = 0

    with open(PATH, encoding="utf-8") as file:
        for raw in file:
            if not raw.strip():
                continue

            record = parse_record(raw)
            if record["status"] == "cancelled":
                cancelled += 1
                continue
            records.append(record)

    return records, cancelled


def totals_by(records, key):
    totals = {}
    counts = {}

    for record in records:
        name = record[key]
        totals[name] = totals.get(name, 0.0) + record["amount"]
        counts[name] = counts.get(name, 0) + 1

    return totals, counts


def main():
    records, cancelled = load_records()
    item_totals, item_counts = totals_by(records, "item_name")
    date_totals, _ = totals_by(records, "order_date")

    top_name = max(item_totals, key=item_totals.get)
    dates = sorted(date_totals)

    report = {
        "company": "ThelaGari",
        "week": f"{dates[0]} → {dates[-1]}",
        "counted": len(records),
        "cancelled": cancelled,
        "grand_total": round(sum(item_totals.values()), 2),
        "top_item": {
            "item_name": top_name,
            "orders": item_counts[top_name],
            "total_amount": round(item_totals[top_name], 2),
        },
        "by_item": {
            name: round(item_totals[name], 2) for name in sorted(item_totals)
        },
        "by_date": {
            date: round(date_totals[date], 2) for date in sorted(date_totals)
        },
    }

    os.makedirs(OUTDIR, exist_ok=True)
    report_path = os.path.join(OUTDIR, "report_week2.json")

    with open(report_path, "w", encoding="utf-8") as file:
        json.dump(report, file, ensure_ascii=False, indent=2)

    with open(report_path, encoding="utf-8") as file:
        loaded = json.load(file)

    print("===== লেভেল ৩ — JSON রিপোর্ট =====")
    print()
    print(f"লেখা হলো: {os.path.relpath(report_path, start=os.getcwd())}")
    print()
    print(f"grand_total        = {loaded['grand_total']}   ← type {type(loaded['grand_total']).__name__}")
    print(f"top_item.item_name = {loaded['top_item']['item_name']}")
    print(f"by_item-এ ঘর       = {len(loaded['by_item'])}টা")


if __name__ == "__main__":
    main()
