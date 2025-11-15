from typing import List

from django.db.models import QuerySet

from .domain import SimpleEntry, get_rate
from .models import Account, MonthlyEntry
from .types import AccountView

def get_accounts_details_for_month(month: str) -> List[AccountView]:

    accounts: QuerySet[Account] = Account.objects.filter(is_active=True).order_by("id")

    # Fetch entries for this month and index by account_id in Python
    entries_qs = (
        MonthlyEntry.objects
        .filter(month=month, account__in=[a.id for a in accounts])
        .only("account_id","net_euro_balance", "net_balance", "expense", "revenue", "internal_in", "internal_out")
    )
    entries_by_acc = {e.account_id: e for e in entries_qs}
    results: List[AccountView] = []
    for acc in accounts:
        entry = entries_by_acc.get(acc.id)  # None if missing
        summary = MonthlyEntry.values_to_dict(entry)
        results.append(
            AccountView(
                id=acc.id,
                name=str(acc),
                balance_euro=summary["euro_balance"],
                balance=summary["balance"],
                base_expenses=summary["base_expense"],
                base_revenues=summary["base_revenue"],
                expenses=summary["expense"],
                revenues=summary["revenue"],
                transfers_in=summary["internal_in"],
                transfers_out=summary["internal_out"],
            )
        )

    return results



def update_balance(account_id: int, month: str, balance: float):
    """Met à jour le solde d’un compte pour un mois donné."""
    acc = Account.objects.get(pk=account_id)
    entry, _ = MonthlyEntry.objects.get_or_create(account=acc, month=month)
    entry.net_balance = float(balance)
    entry.net_euro_balance = entry.net_balance * get_rate(acc.currency, "EUR")

    entry.save()

def update_expenses_and_revenue(account_id: int, month: str, types:str,amount:float=0.0):
    if types == "expense":
        se = SimpleEntry(
            expense=amount,
        )
    else:
        se = SimpleEntry(
            revenue=amount,
        )
    sync = True
    _line_movement(account_id, month, se,sync)

def execute_transfer(
        date_iso: str,
        from_account: int,
        to_account: int,
        from_amount: float = None,
        fx_override: float = None,
) -> None:
    src_acc = Account.objects.get(pk=from_account)
    dest_acc = Account.objects.get(pk=to_account)
    if fx_override is not None:
        rate=fx_override
    else:
        rate=get_rate(src_acc.currency,dest_acc.currency)
    to_amount = from_amount * rate
    _line_movement(from_account, date_iso, SimpleEntry(internal_out=from_amount))
    _line_movement(to_account, date_iso, SimpleEntry(internal_in=to_amount))


def _line_movement(account_id: int, month: str, inputs: SimpleEntry,sync:bool=False) -> None:
    account = Account.objects.get(pk=account_id)
    entry, _ = MonthlyEntry.objects.get_or_create(account=account, month=month)
    if sync:
        entry.base_expense = round(inputs.expense, 1) if inputs.expense is not None else entry.base_expense
        entry.base_revenue = round(inputs.revenue, 1) if inputs.revenue is not None else entry.base_revenue
    entry.internal_in = round(inputs.internal_in, 1) if inputs.internal_in is not None else entry.internal_in
    entry.internal_out = round(inputs.internal_out, 1) if inputs.internal_out is not None else entry.internal_out

    entry.deduct_internal_transfer()

    entry.save()
