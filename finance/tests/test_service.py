import pytest

from finance import services
from finance.domain import SimpleEntry
from finance.models import Account, MonthlyEntry
from finance.services import update_balance, execute_transfer, line_movement

@pytest.mark.django_db
def test_update_balance(monkeypatch):
    monkeypatch.setattr(services, "get_rate", lambda *_: 0.2)

    a1 = Account.objects.create(family="EPARGNE", category="COURANT", holder="BCR", currency="RON")
    update_balance(a1.id, "2025-11", 10000)
    e1 = MonthlyEntry.objects.get(account=a1)
    assert e1.net_balance == 10000
    assert e1.net_euro_balance == 2000
    assert e1.expense == 0


@pytest.mark.django_db
def test_line_movement_update_part():
    month = "2025-11"
    a1 = Account.objects.create(family="EPARGNE", category="COURANT", holder="BCR", currency="RON")
    e1 = MonthlyEntry.objects.create(
        account=a1,
        month=month,
        net_balance=400,
        expense=200,
        revenue=0,
        internal_in=0,
        internal_out=0,
    )
    arrange = SimpleEntry(internal_out=100)
    line_movement(a1.id, month, arrange)
    e1.refresh_from_db()
    assert e1.net_balance == 400
    assert e1.expense == 100
    assert e1.revenue == 0
    assert e1.internal_in == 0
    assert e1.internal_out == 100


@pytest.mark.django_db
def test_transfer_only(monkeypatch):
    monkeypatch.setattr(services, "get_rate", lambda *_: 1.0)
    month = "2025-11"
    a1 = Account.objects.create(family="EPARGNE", category="COURANT", holder="BCR", currency="RON")
    a2 = Account.objects.create(family="INVEST", category="PRIVATE-EQUITY", holder="FUNDORA", currency="EUR")
    e1 = MonthlyEntry.objects.create(
        account=a1,
        month=month,
        net_balance=1000,
        expense=2000,
        revenue=100,
    )
    e2 = MonthlyEntry.objects.create(
        account=a2,
        month=month,
        net_balance=0,
        expense=500,
        revenue=3000,
    )
    execute_transfer(
        month, a1.id, a2.id, from_amount=333
    )
    e1.refresh_from_db()
    e2.refresh_from_db()
    assert e1.expense == 1667
    assert e1.internal_out == 333
    assert e2.expense == 500
    assert e2.revenue == 2667
    assert e2.internal_in == 333


@pytest.mark.django_db
@pytest.mark.parametrize("arrange, expected", [
    (
            SimpleEntry(balance=1000, expense=2000, revenue=500, internal_in=200, internal_out=1000),
            SimpleEntry(balance=1000, expense=1000, revenue=300, internal_in=200, internal_out=1000),
    ),
    (
            SimpleEntry(balance=1000, revenue=2000),
            SimpleEntry(balance=1000, expense=0, revenue=2000, internal_in=0, internal_out=0),
    ),
    (
            SimpleEntry(),
            SimpleEntry(balance=0, expense=0, revenue=0, internal_in=0, internal_out=0),
    ),
])
def test_line_movement_first_time_parametrized(db, arrange, expected):
    month = "2025-11"
    a1 = Account.objects.create(family="EPARGNE", category="COURANT", holder="BCR", currency="RON")

    line_movement(a1.id, month, arrange)
    row = MonthlyEntry.objects.get(account=a1, month=month)

    assert row.expense == expected.expense
    assert row.revenue == expected.revenue
    assert row.internal_in == expected.internal_in
    assert row.internal_out == expected.internal_out
