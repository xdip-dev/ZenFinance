from .domain import SimpleEntry, get_rate
from .models import Account, MonthlyEntry






def update_balance(account_id: int, month: str, balance: float):
    """Met à jour le solde d’un compte pour un mois donné."""
    acc = Account.objects.get(pk=account_id)
    entry, _ = MonthlyEntry.objects.get_or_create(account=acc, month=month)
    entry.net_balance = float(balance)
    entry.net_euro_balance = entry.net_balance * get_rate(acc.currency, "EUR")
    entry.save()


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
    line_movement(from_account, date_iso, SimpleEntry(internal_out=from_amount))
    line_movement(to_account, date_iso, SimpleEntry(internal_in=to_amount))


def line_movement(account_id: int, month: str, inputs: SimpleEntry) -> None:
    account = Account.objects.get(pk=account_id)
    entry, _ = MonthlyEntry.objects.get_or_create(account=account, month=month)
    entry.expense = inputs.expense if inputs.expense is not None else entry.expense
    entry.revenue = inputs.revenue if inputs.revenue is not None else entry.revenue
    entry.internal_in = inputs.internal_in if inputs.internal_in is not None else entry.internal_in
    entry.internal_out = inputs.internal_out if inputs.internal_out is not None else entry.internal_out

    entry.deduct_internal_transfer()

    entry.save()
