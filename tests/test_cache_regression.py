from datetime import date
import vatcalc.tax as t


def test_regression_cached_total_price_should_follow_on_date(monkeypatch):
    """
    Expect: VAT rate should follow on_date.
    Actual: use_cache=True uses date.today() + country-only cache, so cross-date calls fail.
    """

    class FakeDate(date):
        @classmethod
        def today(cls):
            # Fix "today" at 2019-09-30 (JP rate should be 8%).
            return cls(2019, 9, 30)

    monkeypatch.setattr(t, "date", FakeDate)
    t.vat_rate_cached.cache_clear()

    # on_date=2019-10-01 should be 10% => 110.0
    got = t.total_price_with_vat(100.0, "JP", FakeDate(2019, 10, 1), use_cache=True)
    assert got == 110.0  # Currently fails: returns 108.0


def test_regression_cached_rate_should_update_when_today_changes(monkeypatch):
    """
    Expect: when "today" changes from 2019-09-30 to 2019-10-01, JP rate should go from 8% to 10%.
    Actual: cache key only uses country, so second call still returns the old rate.
    """

    class FakeDate1(date):
        @classmethod
        def today(cls):
            return cls(2019, 9, 30)

    class FakeDate2(date):
        @classmethod
        def today(cls):
            return cls(2019, 10, 1)

    monkeypatch.setattr(t, "date", FakeDate1)
    t.vat_rate_cached.cache_clear()
    first = t.vat_rate_cached("JP")
    assert first == 0.08

    # Switch "today" to 2019-10-01; expect 0.10
    monkeypatch.setattr(t, "date", FakeDate2)
    second = t.vat_rate_cached("JP")
    assert second == 0.10  # Currently fails: still 0.08
