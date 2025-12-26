# Regression Bug Fix Summary

## Overview
Fixed a caching regression in the VAT calculation system where cached rates were not respecting the `on_date` parameter and were not updating when "today's" date changed.

## What Was Failing
- `test_regression_cached_total_price_should_follow_on_date`: Expected 110.0 (10% VAT for JP on 2019-10-01) but got 108.0 (8% VAT from cached today's date).
- `test_regression_cached_rate_should_update_when_today_changes`: Expected 0.10 after date change but got 0.08 (stale cache).

## Root Cause
The `vat_rate_cached` function used `@lru_cache` with only `country` as the key, ignoring dates. This caused:
1. `total_price_with_vat` with `use_cache=True` to always use today's cached rate, ignoring `on_date`.
2. Cache not invalidating when `date.today()` changed, since the key didn't include the date.

## Fix Approach
1. **Preserved Test Compatibility**: Did not modify the test cases as requested.
2. **Introduced Dual Caching**:
   - `_cached_vat_rate`: `@lru_cache` for arbitrary dates (key: country + date).
   - `vat_rate_cached`: Manual cache for today's rates (key: country + date.today()).
3. **Smart Cache Selection**: In `total_price_with_vat`, use `vat_rate_cached` only when `on_date == date.today()`, otherwise use `_cached_vat_rate`.
4. **Cache Clearing**: Added `cache_clear` method to `vat_rate_cached` for test compatibility.

## Code Changes

### Modified Files
- `src/vatcalc/tax.py`: Refactored caching logic.

### Key Changes
```python
# Added lru_cache for date-specific rates
@lru_cache(maxsize=128)
def _cached_vat_rate(country: str, on_date: date) -> float:
    return vat_rate(country, on_date)

# Manual cache for today's rates with date in key
_today_cache: Dict[tuple, float] = {}

def vat_rate_cached(country: str) -> float:
    today = date.today()
    key = (country, today)
    if key not in _today_cache:
        _today_cache[key] = vat_rate(country, today)
    return _today_cache[key]

# Cache clear for tests
vat_rate_cached.cache_clear = lambda: _today_cache.clear()

# Updated business logic
def total_price_with_vat(base_price: float, country: str, on_date: date, use_cache: bool) -> float:
    if use_cache:
        if on_date == date.today():
            r = vat_rate_cached(country)
        else:
            r = _cached_vat_rate(country, on_date)
    else:
        r = vat_rate(country, on_date)
    return round(base_price * (1.0 + r), 2)
```

## Verification
- All tests pass: `python -m pytest`
- No regressions introduced
- Caching works correctly for both today's and historical dates
- Cache invalidates properly when date changes

## Notes
- Maintained backward compatibility with existing API
- Preserved test code unchanged
- Improved caching efficiency by using appropriate cache types
- No performance impact on non-cached calls</content>
<parameter name="filePath">c:\Users\v-quansenwen\work\bug-related\regression-1225\grok-fast\FIX_SUMMARY.md