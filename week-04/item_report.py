#!/usr/bin/env python3
"""Create the Module 4 item-wise sales report."""

import os

import sales_tools


SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(
    SCRIPT_DIR,
    "..",
    "ostad-de-bootcamp",
    "module-04",
    "data",
    "raw_sales_week2.txt",
)


def parse_record(raw):
    """Convert one semicolon-separated sales line into a clean dictionary."""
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


def totals_by(records, key):
    """Return total sales and order counts grouped by the requested key."""
    totals = {}
    counts = {}

    for record in records:
        name = record[key]
        totals[name] = totals.get(name, 0.0) + record["amount"]
        counts[name] = counts.get(name, 0) + 1

    return totals, counts


def main():
    with open(PATH, encoding="utf-8") as file:
        lines = [line.strip() for line in file if line.strip()]

    records = []
    cancelled = 0

    for raw in lines:
        record = parse_record(raw)
        if record["status"] == "cancelled":
            cancelled += 1
            continue
        records.append(record)

    totals, counts = totals_by(records, "item_name")

    print("===== লেভেল ১ — পণ্য ধরে হিসাব =====")
    print()
    print(
        f"মোট লাইন: {len(lines)}টা  ·  বাতিল: {cancelled}টা  ·  "
        f"হিসাবে: {len(records)}টা"
    )
    print()
    print("পণ্য ধরে হিসাব")

    for name in sorted(totals):
        print(
            f"   {name:<20} {counts[name]}টা   "
            f"{sales_tools.taka(totals[name])}"
        )

    grand_total = sum(totals.values())
    print(
        f"   {'সব মিলিয়ে':<20} {len(records)}টা   "
        f"{sales_tools.taka(grand_total)}"
    )
    print()

    top_name = max(totals, key=totals.get)
    print(
        f"সবচেয়ে বেশি বিক্রি: {top_name} — "
        f"{sales_tools.taka(totals[top_name])} "
        f"({counts[top_name]}টা অর্ডার)"
    )


if __name__ == "__main__":
    main()
