from dataclasses import dataclass
from typing import Optional, Protocol


@dataclass
class SimpleEntry:
    currency: str
    balance: float = 0.0
    expense: float = 0.0
    revenue: float = 0.0
    internal_in: float = 0.0
    internal_out: float = 0.0


class FxResolver(Protocol):
    """Interface pour résoudre les taux FX (mockable)."""
    def get_rate(self, date_iso: str, from_ccy: str, to_ccy: str) -> float:
        raise NotImplementedError


def apply_direct_move(entry: SimpleEntry, expense=None, revenue=None):
    """Ajoute une dépense ou un revenu au mois courant."""
    if expense:
        entry.expense = min(float(expense) - float(entry.internal_out),0)
    if revenue:
        entry.revenue = min(revenue-entry.internal_in,0)


def compute_transfer(src: SimpleEntry, dest: SimpleEntry, date_iso: str,
                     amount_src=None, amount_dest=None,
                     fx_override=None, fx_resolver: Optional[FxResolver]=None):
    """Transfert interne sans impact sur P&L."""
    if src.currency == dest.currency:
        rate = 1.0
    else:
        rate = fx_override or fx_resolver.get_rate(date_iso, src.currency, dest.currency)

    if amount_src is None and amount_dest is None:
        raise ValueError("Fournir amount_src ou amount_dest")

    if amount_src is None:
        amount_src = amount_dest / rate
    if amount_dest is None:
        amount_dest = amount_src * rate

    src.internal_out += amount_src
    dest.internal_in += amount_dest

    return amount_src, amount_dest, rate


def monthly_kpis(entries: list[SimpleEntry]):
    expenses = sum(e.expense for e in entries)
    revenues = sum(e.revenue for e in entries)
    return {
        "expenses": expenses,
        "revenues": revenues,
        "pnl": revenues - expenses,
    }

def compute_line(entry:SimpleEntry)-> SimpleEntry:
    real_expenses = entry.expense - entry.internal_out
    real_revenues = entry.revenue - entry.internal_in
    return SimpleEntry(
        balance=entry.balance,
        expense=max(real_expenses,0),
        revenue=max(real_revenues,0),
        internal_in=entry.internal_in,
        internal_out=entry.internal_out,
        currency=entry.currency,
    )