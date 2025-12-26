# VAT Cache Regression

Minimal Python project demonstrating an LRU cache regression where date-sensitive VAT rates become incorrectly cached per country only. Two pytest cases reproduce the issue.

## Structure

- src/vatcalc/tax.py: VAT rate logic with buggy cache
- tests/test_cache_regression.py: failing regression tests

## Run

```bash
pip install -r requirements.txt
python -m pytest -q
```
