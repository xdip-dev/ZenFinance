import pytest
from django.test import SimpleTestCase

from finance.domain import SimpleEntry, apply_direct_move, compute_transfer, monthly_kpis, FxResolver, compute_line


class DummyFxResolver(FxResolver):
    def get_rate(self, date_iso, from_ccy, to_ccy):
        return 0.20 if from_ccy == "RON" else 5.0


class TestDomainLogic(SimpleTestCase):
    def test_transfer_ron_to_eur(self):
        src = SimpleEntry(currency="RON")
        dst = SimpleEntry(currency="EUR")

        a_src, a_dst, fx = compute_transfer(src, dst, "2025-11-30", amount_src=5000, fx_resolver=DummyFxResolver())

        self.assertAlmostEqual(fx, 0.20)
        self.assertAlmostEqual(a_src, 5000)
        self.assertAlmostEqual(a_dst, 1000)
        self.assertAlmostEqual(src.internal_out, 5000)
        self.assertAlmostEqual(dst.internal_in, 1000)

    @pytest.mark.skip
    def test_direct_moves_pnl(self):
        e = SimpleEntry(currency="RON")
        apply_direct_move(e, expense=2000)
        apply_direct_move(e, revenue=500)
        kpi = monthly_kpis([e])
        self.assertEqual(kpi["pnl"], -1500)

    def test_compute_line(self):
        test_cases = [
            # (input_entry, expected_expense, expected_revenue)
            (
                SimpleEntry(currency="RON", balance=1000, expense=2000, revenue=500, internal_in=200,
                            internal_out=1000),
                1000, 300
            ),
            (
                SimpleEntry(currency="EUR", balance=500, expense=800, revenue=100, internal_in=0, internal_out=0),
                800, 100
            ),
            (
                SimpleEntry(currency="USD", balance=0, expense=0, revenue=0, internal_in=100, internal_out=200),
                0, 0
            ),
        ]

        for entry, expected_expense, expected_revenue in test_cases:
            s = compute_line(entry)
            with self.subTest(entry=entry.currency):
                self.assertEqual(s.balance, entry.balance)
                self.assertEqual(s.expense, expected_expense)
                self.assertEqual(s.revenue, expected_revenue)
                self.assertEqual(s.internal_in, entry.internal_in)
                self.assertEqual(s.internal_out, entry.internal_out)
