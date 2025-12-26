Title: Fix — VAT caching regression (country-only cache key)
Date: 2025-12-26
Author: GitHub Copilot

Summary
-------
What failed
- Cached VAT lookups returned stale/incorrect rates across dates (e.g. JP returned 8% for 2019-10-01 when it should be 10%).

Root cause (brief)
- vat_rate_cached used an lru_cache that did not include the evaluated date in its cache key; callers of the public API (and total_price_with_vat) could receive a cached rate computed for a different date (or for the default None key).

What I changed (files)
- src/vatcalc/tax.py
  - Made the cached function date-aware by adding an internal @_vat_rate_cached(country, on_date) and a thin public wrapper vat_rate_cached(country, on_date=None).
  - Ensured total_price_with_vat forwards the requested on_date when use_cache=True.
  - Preserved vat_rate_cached.cache_clear and cache_info APIs.

Patch (essence)
- Cache key now includes date (country + date).
- Public API preserved; default behavior (on_date omitted => today) unchanged.

Commands I ran (exact)
- .venv/Scripts/python.exe -m pip install -q pytest
- .venv/Scripts/python.exe -m pytest -q
- .venv/Scripts/python.exe -m pytest tests/test_cache_regression.py::test_regression_cached_rate_should_update_when_today_changes -q

Test/verification
- Result: 2 passed, 0 failed (full suite).
- Reproduced failing behavior before change; after change both regression tests pass.

Suggested commit message / PR title
- Fix: make vat_rate_cached date-aware (cache keyed by country+date) — fixes date-based caching regression

Notes for reviewers
- Behavior preserved for callers that omit on_date; caching is now deterministic per-day.
- Tradeoff: cache entries are per-date (bounded by existing lru_cache maxsize). This is intentional and correct for historical-rate lookups.

How to revert (if needed)
- git checkout -- src/vatcalc/tax.py

Follow-ups (optional)
- Add an extra regression test exercising vat_rate_cached.cache_info across multiple dates (currently covered by existing tests).
- Add a short entry to CHANGELOG.md or KNOWN_ISSUE.md referencing this fix.

If you want, I can open a branch + PR and include the minimal test(s) or changelog entry.