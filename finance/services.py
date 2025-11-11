from .models import Account, MonthlyEntry
from .domain import SimpleEntry, apply_direct_move, compute_transfer

def add_direct_move(account_id: int, expense=None, revenue=None):
    acc = Account.objects.get(pk=account_id)
    entry, _ = MonthlyEntry.objects.get_or_create(account=acc, month="2025-11")
    se = SimpleEntry(currency=acc.currency, expense=entry.expense, revenue=entry.revenue)
    apply_direct_move(se, expense=expense, revenue=revenue)
    entry.expense = se.expense
    entry.revenue = se.revenue
    entry.save()


def update_balance(account_id: int, month: str, balance: float):
    """Met à jour le solde d’un compte pour un mois donné."""
    acc = Account.objects.get(pk=account_id)
    entry, _ = MonthlyEntry.objects.get_or_create(account=acc, month=month)
    entry.net_balance = float(balance)
    entry.save()


def execute_transfer(date_iso: str, src_id: int, dest_id: int,
                     amount_src=None, amount_dest=None, fx_override=None):
    """Exécute un transfert interne entre comptes."""
    src = Account.objects.get(pk=src_id)
    dest = Account.objects.get(pk=dest_id)
    src_entry, _ = MonthlyEntry.objects.get_or_create(account=src, month=date_iso[:7])
    dest_entry, _ = MonthlyEntry.objects.get_or_create(account=dest, month=date_iso[:7])

    def resolver(date, from_ccy, to_ccy):
        # Ici, on pourrait interroger un modèle FxRate si tu en as un.
        return 0.20 if from_ccy == "RON" and to_ccy == "EUR" else 5.0

    src_se = SimpleEntry(currency=src.currency, internal_out=src_entry.internal_out)
    dest_se = SimpleEntry(currency=dest.currency, internal_in=dest_entry.internal_in)
    amount_src, amount_dest, rate = compute_transfer(
        src_se, dest_se, date_iso,
        amount_src=amount_src, amount_dest=amount_dest,
        fx_override=fx_override, fx_resolver=type("R", (), {"get_rate": staticmethod(resolver)})(),
    )

    src_entry.internal_out = src_se.internal_out
    dest_entry.internal_in = dest_se.internal_in
    src_entry.save()
    dest_entry.save()

def line_movement(update_entry:SimpleEntry):
    pass

