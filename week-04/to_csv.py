#!/usr/bin/env python3
"""Create clean and item-summary CSV files for the Module 4 assignment."""

import csv
import os

import sales_tools


SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))

DATA_CANDIDATES = [
    # When this file is in module-04/assignments/.
    os.path.join(SCRIPT_DIR, "..", "data", "raw_sales_week2.txt"),
    # When this file is in data-engineering-journey/week-04/.
    os.path.join(
        SCRIPT_DIR,
        "..",
        "ostad-de-bootcamp",
        "module-04",
        "data",
        "raw_sales_week2.txt",
    ),
]

if os.path.basename(SCRIPT_DIR) == "assignments":
    OUTDIR = os.path.abspath(
        os.path.join(SCRIPT_DIR, "..", "output", "assignment")
    )
else:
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


def find_data_file():
    """Return the raw-data path that exists for the current script location."""
    for candidate in DATA_CANDIDATES:
        path = os.path.abspath(candidate)
        if os.path.isfile(path):
            return path

    checked = "\n".join(f"  - {os.path.abspath(path)}" for path in DATA_CANDIDATES)
    raise FileNotFoundError(f"raw_sales_week2.txt পাওয়া যায়নি। খোঁজা হয়েছে:\n{checked}")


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


def load_records(path):
    """Read the raw file and exclude only cancelled orders."""
    records = []

    with open(path, encoding="utf-8") as file:
        for raw in file:
            if not raw.strip():
                continue

            record = parse_record(raw)
            if record["status"] == "cancelled":
                continue
            records.append(record)

    return records


def totals_by(records, key):
    """Return total sales and order counts grouped by the requested key."""
    totals = {}
    counts = {}

    for record in records:
        name = record[key]
        totals[name] = totals.get(name, 0.0) + record["amount"]
        counts[name] = counts.get(name, 0) + 1

    return totals, counts


def write_clean_csv(path, records):
    """Write all counted records with the required header order."""
    with open(path, "w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(records)


def write_item_summary(path, totals, counts):
    """Write item totals sorted alphabetically by item name."""
    fields = ["item_name", "orders", "total_amount"]

    with open(path, "w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()

        for name in sorted(totals):
            writer.writerow(
                {
                    "item_name": name,
                    "orders": counts[name],
                    "total_amount": round(totals[name], 2),
                }
            )


def read_clean_csv(path):
    """Read the clean CSV and restore numeric fields to numeric types."""
    records = []

    with open(path, encoding="utf-8", newline="") as file:
        for row in csv.DictReader(file):
            row["quantity"] = int(row["quantity"])
            row["amount"] = float(row["amount"])
            records.append(row)

    return records


def display_path(path):
    """Return a readable path relative to the current working directory."""
    return os.path.relpath(path, start=os.getcwd())


def main():
    data_path = find_data_file()
    records = load_records(data_path)
    totals, counts = totals_by(records, "item_name")

    os.makedirs(OUTDIR, exist_ok=True)
    clean_path = os.path.join(OUTDIR, "sales_week2_clean.csv")
    summary_path = os.path.join(OUTDIR, "item_summary.csv")

    write_clean_csv(clean_path, records)
    write_item_summary(summary_path, totals, counts)

    print("===== লেভেল ২ — পরিষ্কার CSV =====")
    print()
    print(
        f"লেখা হলো: {display_path(clean_path)}  "
        f"({len(records)}টা সারি + হেডার)"
    )
    print(
        f"লেখা হলো: {display_path(summary_path)}  "
        f"({len(totals)}টা সারি + হেডার)"
    )
    print()

    back = read_clean_csv(clean_path)
    grand_total = sum(record["amount"] for record in back)

    print(f"CSV থেকে ফেরত পড়লাম: {len(back)}টা record")
    print(f"সব মিলিয়ে: {sales_tools.taka(grand_total)}   ← মিলে গেছে")


if __name__ == "__main__":
    main()
