# Module 5 — Level 3 Reflection

`RetryingExtractor` is an `Extractor` through inheritance, so the pipeline can use it anywhere an ordinary extractor is expected. It also contains another extractor through composition, which lets it add retry behavior without changing the extractor that actually reads the data. This keeps the retry logic reusable and keeps each class focused on one job.

Yes, the same wrapper could be used with a future `ApiExtractor` without changing the `Pipeline`, `WeekTransformer`, or loader classes. For example:

```python
api_extractor = ApiExtractor("https://example.com/orders")
retrying_api = RetryingExtractor(api_extractor)

pipeline = Pipeline(
    extractor=retrying_api,
    transformer=WeekTransformer(),
    loaders=[CsvLoader("output/orders_week3_clean.csv")],
    reject_loader=RejectLoader("output/rejected.csv"),
)

pipeline.run()
```

As long as `ApiExtractor.extract()` follows the same extractor contract and raises `TransientError` for temporary failures, `RetryingExtractor` can retry it automatically.
