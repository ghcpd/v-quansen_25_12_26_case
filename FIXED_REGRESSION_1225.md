Fix record — regression #1225
=============================

Summary
-------
- Problem: vat_rate_cached returned stale VAT rates because the cache key omitted the date.
- Fix: make the cache key include the effective date and ensure total_price_with_vat passes the requested date when using the cache.

Root cause
----------
vat_rate_cached was decorated with lru_cache using only `country` as the key while the returned rate depends on a date (either `on_date` passed by callers or `date.today()`). The result was a country-only cache that returned stale rates across date changes.

What I changed (how)
---------------------
- Introduced a small cached helper _vat_rate_cached(country, key_date) and made vat_rate_cached(...) a thin wrapper that normalizes on_date (defaults to today) and forwards to the helper.
- Updated total_price_with_vat to pass the requested on_date into vat_rate_cached when use_cache is True.
- Exposed cache_clear and cache_info on the wrapper so existing tests calling vat_rate_cached.cache_clear still work.

Files modified
--------------
- src/vatcalc/tax.py — adjusted caching logic and updated total_price_with_vat.

Behavior preserved / compatibility
---------------------------------
- Public signature vat_rate_cached(country[, on_date]) is preserved.
- cache_clear and cache_info are still available.
- Caching now keys by (country, date) — avoids stale cross-date results.

Verification
------------
- Ran unit tests: pytest -q (all tests pass).
- Focus tests: tests/test_cache_regression.py now pass.

Commands used
-------------
- pytest -q
- PYTHONPATH=src python -c "..." (ad-hoc verification script used during debugging)

Notes / rationale
-----------------
- Kept change minimal and backward compatible.
- Chose to key cache by date rather than disabling caching because caching is correct if keyed properly.
- Potential consequence: cache entries multiply by date; retained maxsize=128 as before.

Author
------
Made by GitHub Copilot — small, targeted fix; tests validate behavior.
