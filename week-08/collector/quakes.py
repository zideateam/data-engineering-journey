#!/usr/bin/env python3
"""Collect January 2026 magnitude 5+ earthquakes from the USGS API."""

from collections import defaultdict
import argparse
from pathlib import Path

import pandas as pd
import requests

API_URL = "https://earthquake.usgs.gov/fdsnws/event/1/query"
COUNT_URL = "https://earthquake.usgs.gov/fdsnws/event/1/count"
START_TIME = "2026-01-01"
END_TIME = "2026-02-01"
MIN_MAGNITUDE = 5
PAGE_SIZE = 50
OUTPUT_DIR = Path("data/quakes")
INCOMPLETE_DIR = Path("data/quakes_incomplete")


def api_params(**extra):
    params = {
        "starttime": START_TIME,
        "endtime": END_TIME,
        "minmagnitude": MIN_MAGNITUDE,
    }
    params.update(extra)
    return params


def expected_count() -> int:
    response = requests.get(COUNT_URL, params=api_params(), timeout=30)
    response.raise_for_status()
    return int(response.text.strip())


def fetch_page(offset: int) -> list[dict]:
    response = requests.get(
        API_URL,
        params=api_params(format="geojson", limit=PAGE_SIZE, offset=offset),
        timeout=30,
    )
    response.raise_for_status()
    return response.json().get("features", [])


def feature_to_row(feature: dict) -> dict:
    properties = feature.get("properties", {})
    coordinates = feature.get("geometry", {}).get("coordinates", [None, None])
    return {
        "id": feature.get("id"),
        "time": pd.to_datetime(properties.get("time"), unit="ms", utc=True),
        "magnitude": properties.get("mag"),
        "place": properties.get("place"),
        "latitude": coordinates[1] if len(coordinates) > 1 else None,
        "longitude": coordinates[0] if coordinates else None,
    }


def write_daily_parquet(rows: list[dict], output_dir: Path) -> int:
    frame = pd.DataFrame(rows, columns=[
        "id", "time", "magnitude", "place", "latitude", "longitude"
    ])
    if frame.empty:
        return 0

    frame["time"] = pd.to_datetime(frame["time"], utc=True)
    written = 0
    for day, daily in frame.groupby(frame["time"].dt.strftime("%Y-%m-%d")):
        year, month, day_number = day.split("-")
        folder = output_dir / f"year={year}" / f"month={month}" / f"day={day_number}"
        folder.mkdir(parents=True, exist_ok=True)
        daily.to_parquet(folder / "quakes.parquet", index=False)
        written += len(daily)
    return written


def collect(skip_last_page: bool = False) -> tuple[int, int]:
    expected = expected_count()
    rows_by_id = {}
    offset = 1
    while len(rows_by_id) < expected:
        if skip_last_page and len(rows_by_id) + PAGE_SIZE >= expected:
            break
        features = fetch_page(offset)
        if not features:
            break
        for feature in features:
            row = feature_to_row(feature)
            if row["id"]:
                rows_by_id[row["id"]] = row
        if len(features) < PAGE_SIZE:
            break
        offset += PAGE_SIZE

    output_dir = OUTPUT_DIR if len(rows_by_id) == expected else INCOMPLETE_DIR
    saved = write_daily_parquet(list(rows_by_id.values()), output_dir)
    print(f"expected: {expected}")
    print(f"saved:    {saved}")
    if expected != saved:
        print(
            "WARNING: incomplete collection; "
            f"saved data was written to {output_dir} for human review"
        )
    return expected, saved


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Collect January 2026 earthquakes")
    parser.add_argument(
        "--skip-last-page",
        action="store_true",
        help="test the incomplete-data review path by skipping the final page",
    )
    args = parser.parse_args()
    collect(skip_last_page=args.skip_last_page)
