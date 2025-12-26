# Known Issue: VAT cache ignores date

## Regression code

```python
@lru_cache(maxsize=128)
def vat_rate_cached(country: str) -> float:
	today = date.today()
	return vat_rate(country, today)
```

## Phenomenon
- With caching enabled (`use_cache=True`), VAT rates become fixed to the first requested date for each country.
- Example: JP requested when "today" is 2019-09-30 caches 8%. A later call for 2019-10-01 still returns 8% instead of 10%, yielding incorrect totals (e.g., 108.0 instead of 110.0 on a 100.0 base price).
- The provided regression tests in `tests/test_cache_regression.py` both fail, demonstrating the stale rate across date changes.