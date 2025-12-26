# Fix Record: Regression 1225 (VAT cache/date bug) ✅

## Summary
- Failing tests: `tests/test_cache_regression.py` (two tests). The issue: cached VAT rates were incorrectly shared across different dates.
- Result: calls expecting a rate for a specific `on_date` could receive a stale rate computed for a different date.

## Root cause
- `vat_rate_cached` was implemented with `@lru_cache` and keyed only by `country`, while the computed rate depends on a date (either `date.today()` or an explicit `on_date`). This allowed stale values to be returned when the effective date changed.

## Changes made
- File modified: `src/vatcalc/tax.py`
  - Added `Optional` import from `typing`.
  - Created an internal cached function `_vat_rate_cache_key(country, on_date)` decorated with `@lru_cache` (keyed by both country and date).
  - Added a wrapper `vat_rate_cached(country, on_date=None)` that defaults to `date.today()` when `on_date` is not provided and calls the cached helper.
  - Exposed `vat_rate_cached.cache_clear` and `vat_rate_cached.cache_info` by delegating to the internal cached helper, preserving test and caller expectations.
  - Updated `total_price_with_vat` to pass `on_date` into the cached function when `use_cache=True`.

## Verification
- Commands used:
  - `python -m pytest -q`
- Outcome: `2 passed` (both regression tests now pass).
- Tests that validate the fix:
  - `test_regression_cached_total_price_should_follow_on_date`
  - `test_regression_cached_rate_should_update_when_today_changes`

## Notes for reviewers
- The fix is minimal and preserves the public API: `vat_rate_cached(country)` still works and now correctly uses the current date as part of the cached key.
- Exposing cache control methods keeps backwards compatibility with existing tests that call `vat_rate_cached.cache_clear()`.
- Alternative considered: Remove caching for date-sensitive calls; rejected to keep performance benefits for repeated queries on the same date.

---

If you'd like, I can also:
- Add an explicit test checking `cache_info()` reflects different keys for different dates, or
- Add a short CHANGELOG entry.
