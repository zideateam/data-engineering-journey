SET TimeZone='UTC';

-- Q1. Strongest earthquake in January 2026 and its location.
SELECT id, time, magnitude, place, latitude, longitude
FROM read_parquet('data/quakes/year=*/month=*/day=*/*.parquet')
ORDER BY magnitude DESC, time
LIMIT 1;

-- Q2. UTC day with the most earthquakes.
SELECT CAST(time AS DATE) AS utc_day, COUNT(*) AS earthquake_count
FROM read_parquet('data/quakes/year=*/month=*/day=*/*.parquet')
GROUP BY utc_day
ORDER BY earthquake_count DESC, utc_day
LIMIT 1;

-- Q3. Average book price and number of books for each rating.
SELECT rating, ROUND(AVG(price), 2) AS average_price, COUNT(*) AS book_count
FROM read_parquet('data/books.parquet')
GROUP BY rating
ORDER BY rating;
