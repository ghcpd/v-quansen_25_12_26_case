from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from typing import Dict, List, Optional
from datetime import date as _date

# Allow tests to monkeypatch this module-level date reference
# so "today" can be controlled deterministically.
date = _date


@dataclass(frozen=True)
class RateChange:
    effective_from: date
    rate: float


# Simulated VAT change history per country
VAT_SCHEDULE: Dict[str, List[RateChange]] = {
    "JP": [
        RateChange(date(2014, 4, 1), 0.08),
        RateChange(date(2019, 10, 1), 0.10),
    ],
    "DE": [
        RateChange(date(2007, 1, 1), 0.19),
        RateChange(date(2020, 7, 1), 0.16),  # Example: temporary reduction
        RateChange(date(2021, 1, 1), 0.19),
    ],
}


def vat_rate(country: str, on_date: date) -> float:
    """
    Correct behavior: choose the most recent effective rate not after on_date.
    """
    schedule = VAT_SCHEDULE.get(country)
    if not schedule:
        raise KeyError(f"Unknown country: {country}")

    applicable = [rc for rc in schedule if rc.effective_from <= on_date]
    if not applicable:
        raise ValueError(f"No VAT rate defined for {country} on {on_date}")

    return applicable[-1].rate


@lru_cache(maxsize=128)
def _vat_rate_cache_key(country: str, on_date: date) -> float:
    """Internal cached lookup keyed by (country, on_date)."""
    return vat_rate(country, on_date)


def vat_rate_cached(country: str, on_date: Optional[date] = None) -> float:
    """Cached per-country rate for a specific date (defaults to today)."""
    d = date.today() if on_date is None else on_date
    return _vat_rate_cache_key(country, d)

# Expose cache control methods for tests and callers (mirrors functools.lru_cache API)
vat_rate_cached.cache_clear = _vat_rate_cache_key.cache_clear
vat_rate_cached.cache_info = _vat_rate_cache_key.cache_info


def total_price_with_vat(base_price: float, country: str, on_date: date, use_cache: bool) -> float:
    """
    Business function: compute VAT-inclusive price.
    """
    r = vat_rate_cached(country, on_date) if use_cache else vat_rate(country, on_date)
    return round(base_price * (1.0 + r), 2)
