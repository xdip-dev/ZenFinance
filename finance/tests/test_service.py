import pytest

from finance.domain import SimpleEntry
from finance.models import Account, MonthlyEntry
from finance.services import add_direct_move, update_balance, execute_transfer, line_movement


@pytest.mark.skip
@pytest.mark.django_db
def test_balance_and_transfer_flow():
    a1 = Account.objects.create(family="EPARGNE", category="COURANT", holder="BCR", currency="RON")
    a2 = Account.objects.create(family="INVEST", category="PRIVATE-EQUITY", holder="FUNDORA", currency="EUR")

    update_balance(a1.id, "2025-11", 10000)
    add_direct_move(a1.id, expense=2000, revenue=500)
    execute_transfer("2025-11-30", a1.id, a2.id, amount_src=5000)

    e1 = MonthlyEntry.objects.get(account=a1)
    e2 = MonthlyEntry.objects.get(account=a2)
    assert e1.net_balance == 10000
    assert e1.expense == 2000
    assert e1.revenue == 500
    assert e1.internal_out == 5000
    assert e2.internal_in == 1000  # 5000 * 0.20


@pytest.mark.django_db
def test_update_balance():
    a1 = Account.objects.create(family="EPARGNE", category="COURANT", holder="BCR", currency="RON")
    update_balance(a1.id, "2025-11", 10000)
    e1 = MonthlyEntry.objects.get(account=a1)
    assert e1.net_balance == 10000
    assert e1.expense == 0


@pytest.mark.django_db
def test_line_movement_first_time():
    a1 = Account.objects.create(family="EPARGNE", category="COURANT", holder="BCR", currency="RON")
    # e1 = MonthlyEntry.objects.create(
    #     account=a1,
    #     month="2025-11",
    #     net_balance=0,
    #     expense=0,
    #     revenue=0,
    #     internal_in=0,
    #     internal_out=0,
    # )
    arrange = SimpleEntry(currency="RON", balance=1000, expense=2000, revenue=500, internal_in=200, internal_out=1000)
    s = line_movement(arrange)

