#!/usr/bin/env python3
"""Scrape the Mystery category from the practice books website."""

import re
import time
from decimal import Decimal
from pathlib import Path

import pandas as pd
import requests
from bs4 import BeautifulSoup

CATEGORY_URL = "https://books.toscrape.com/catalogue/category/books/mystery_3/index.html"
OUTPUT_PATH = Path("data/books.parquet")
RATING_VALUES = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}


def parse_page(html: bytes | str) -> list[dict]:
    """Parse one category page and return full titles, numeric prices, ratings."""
    soup = BeautifulSoup(html, "html.parser")
    books = []
    for article in soup.select("article.product_pod"):
        title = article.select_one("h3 a")["title"].strip()
        price_text = article.select_one(".price_color").get_text(strip=True)
        price = Decimal(re.sub(r"[^0-9.]", "", price_text))
        rating_classes = article.select_one(".star-rating").get("class", [])
        rating_word = next(value for value in rating_classes if value in RATING_VALUES)
        books.append({"title": title, "price": float(price), "rating": RATING_VALUES[rating_word]})
    return books


def page_url(page_number: int) -> str:
    if page_number == 1:
        return CATEGORY_URL
    return CATEGORY_URL.replace("index.html", f"page-{page_number}.html")


def website_count(html: bytes) -> int:
    text = BeautifulSoup(html, "html.parser").get_text(" ", strip=True)
    match = re.search(r"(?:There are )?(\d+) results", text)
    if not match:
        raise ValueError("Category count was not found on the page")
    return int(match.group(1))


def collect() -> tuple[int, int]:
    all_books = []
    page_number = 1
    expected = None
    while True:
        response = requests.get(page_url(page_number), timeout=30)
        response.raise_for_status()
        if page_number == 1:
            expected = website_count(response.content)
        page_books = parse_page(response.content)
        if not page_books:
            break
        all_books.extend(page_books)
        soup = BeautifulSoup(response.content, "html.parser")
        if not soup.select_one("li.next a"):
            break
        page_number += 1
        time.sleep(1)

    frame = pd.DataFrame(all_books, columns=["title", "price", "rating"])
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    frame.to_parquet(OUTPUT_PATH, index=False)
    print(f"expected:     {expected}")
    print(f"saved:        {len(frame)}")
    if expected != len(frame):
        raise RuntimeError(f"Book count mismatch: website says {expected}, saved {len(frame)}")
    return expected, len(frame)


if __name__ == "__main__":
    collect()
