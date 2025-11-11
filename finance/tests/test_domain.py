import pytest
from django.test import SimpleTestCase

from finance.domain import get_rate, build_fx_table, BASE_RATES

FX_TABLE = build_fx_table(BASE_RATES)


class TestDomainLogic(SimpleTestCase):
    def test_get_rate_same_currency(self):
        assert get_rate("RON", "RON") == 1.0
        assert get_rate("EUR", "EUR") == 1.0
        assert get_rate("USD", "USD") == 1.0

    def test_get_rate_direct_pairs(self):
        assert get_rate("RON", "EUR") == pytest.approx(0.20)
        assert get_rate("EUR", "USD") == pytest.approx(1.10)
        assert get_rate("USD", "RON") == pytest.approx(4.50)

    def test_get_rate_inverse_pairs(self):
        assert get_rate("EUR", "RON") == pytest.approx(1 / 0.20)
        assert get_rate("USD", "EUR") == pytest.approx(1 / 1.10)
        assert get_rate("RON", "USD") == pytest.approx(1 / 4.50)

    def test_get_rate_unknown_pair(self):
        with pytest.raises(ValueError):
            get_rate("RON", "GBP")