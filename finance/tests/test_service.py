import pytest

from finance import services
from finance.domain import SimpleEntry
from finance.models import Account, MonthlyEntry
from finance.services import update_balance, execute_transfer, _line_movement, update_expenses_and_revenue


@pytest.mark.django_db
def test_update_balance(monkeypatch):
    rate = 0.2
    monkeypatch.setattr(services, "get_rate", lambda *_: rate)

    a1 = Account.objects.create(family="EPARGNE", category="COURANT", holder="BCR", currency="RON")
    update_balance(a1.id, "2025-11", 10000)
    e1 = MonthlyEntry.objects.get(account=a1)
    assert e1.net_balance == 10000
    assert e1.net_euro_balance == 10000 * rate
    assert e1.expense == 0

@pytest.mark.django_db
def test_multiple_declaration_to_not_break_even_with_internals_trx():
    month = "2025-11"
    a1 = Account.objects.create(family="EPARGNE", category="COURANT", holder="BCR", currency="RON")
    e1 = MonthlyEntry.objects.create(
        account=a1,
        month=month,
        expense=0,
        revenue=0,
        internal_in=10,
        internal_out=10,
    )
    update_expenses_and_revenue(a1.id, month, types="expense",amount=100)
    e1.refresh_from_db()
    assert e1.expense == 90
    assert e1.base_expense==100
    assert e1.revenue == 0
    assert e1.base_revenue == 0
    update_expenses_and_revenue(a1.id, month, types="revenue",amount=50)
    e1.refresh_from_db()
    assert e1.base_expense==100
    assert e1.expense == 90
    assert e1.base_revenue == 50
    assert e1.revenue == 40
    update_expenses_and_revenue(a1.id, month, types="expense",amount=200)
    e1.refresh_from_db()
    assert e1.base_expense==200
    assert e1.expense == 190
    assert e1.base_revenue == 50
    assert e1.revenue == 40


@pytest.mark.django_db
def test_deduction_are_not_applied_several_times(monkeypatch):
    rate = 0.2
    monkeypatch.setattr(services, "get_rate", lambda *_: rate)
    month = "2025-11"
    a1_ron = Account.objects.create(family="EPARGNE", category="COURANT", holder="BCR", currency="RON")
    a2_eur = Account.objects.create(family="EPARGNE", category="COURANT", holder="BCR", currency="EUR")
    e1 = MonthlyEntry.objects.create(
        account=a1_ron,
        month=month,
        expense=0,
        revenue=0,
    )

    e2 = MonthlyEntry.objects.create(
        account=a2_eur,
        month=month,
        expense=0,
        revenue=0,
    )
    update_expenses_and_revenue(a1_ron.id, month, types="expense",amount=100)
    e1.refresh_from_db()
    assert e1.expense == 100
    assert e1.base_expense==100
    execute_transfer(
        month, a1_ron.id, a2_eur.id, from_amount=50
    )
    e1.refresh_from_db()
    e2.refresh_from_db()
    assert e1.expense == 50
    assert e1.base_expense==100
    assert e1.internal_out == 50
    execute_transfer(
        month, a2_eur.id, a1_ron.id, from_amount=50
    )
    e1.refresh_from_db()
    e2.refresh_from_db()
    assert e1.base_expense == 100
    assert e1.expense == 50
    assert e1.internal_out == 50
    assert e1.internal_in == 50*rate
    assert e1.revenue == 0

@pytest.mark.django_db
def test_transfer_before_declaration_is_idempotent():
    month = "2025-11"
    a1 = Account.objects.create(family="EPARGNE", category="COURANT", holder="BCR", currency="RON")
    a2 = Account.objects.create(family="EPARGNE", category="COURANT", holder="BCR", currency="RON")
    e1 = MonthlyEntry.objects.create(
        account=a1,
        month=month,
        expense=0,
        revenue=0,
    )
    e2 = MonthlyEntry.objects.create(
        account=a2,
        month=month,
        expense=0,
        revenue=0,
    )
    execute_transfer(
        month, a1.id, a2.id, from_amount=200
    )
    e1.refresh_from_db()
    e2.refresh_from_db()
    assert e1.expense == 0
    assert e2.revenue==0
    assert e1.internal_out == 200
    assert e2.internal_in == 200
    update_expenses_and_revenue(a1.id, month, types="expense", amount=1000)
    e1.refresh_from_db()
    assert e1.base_expense == 1000
    assert e1.expense == 800
    assert e1.internal_out == 200
    assert e2.internal_in == 200
    assert e2.revenue==0
    update_expenses_and_revenue(a2.id, month, types="revenue",amount=500)
    e2.refresh_from_db()
    assert e1.expense == 800
    assert e1.base_expense == 1000
    assert e1.internal_out == 200
    assert e2.internal_in == 200
    assert e2.base_revenue == 500
    assert e2.revenue==300
    execute_transfer(
        month, a1.id, a2.id, from_amount=0
    )
    e1.refresh_from_db()
    e2.refresh_from_db()
    assert e1.expense == 1000
    assert e1.base_expense == 1000
    assert e1.internal_out == 0
    assert e2.internal_in == 0
    assert e2.base_revenue == 500
    assert e2.revenue == 500
