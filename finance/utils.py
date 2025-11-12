from datetime import datetime

from finance.models import Account, MonthlyEntry
from finance.services import get_accounts_details_for_month
from finance.types import DashboardContext, AccountView, Totals, ActiveTab


def run_seed():
    """Recreate demo data each time the server starts."""
    # Remove old data (optional, to reset)
    Account.objects.all().delete()
    MonthlyEntry.objects.all().delete()

    # Create demo accounts
    a1 = Account.objects.create(family="EPARGNE", category="COURANT", holder="Rev", currency="EUR")
    a2 = Account.objects.create(family="EPARGNE", category="SAVINGS", holder="Rev", currency="RON")
    a3 = Account.objects.create(family="INVEST", category="STOCKS", holder="Binace", currency="USD")
    a4 = Account.objects.create(family="EPARGNE", category="COURANT", holder="Bonds", currency="GBP")

    month = datetime.now().strftime("%Y-%m")

    # Add example MonthlyEntry data
    MonthlyEntry.objects.create(account=a1, month=month, net_balance=1000, expense=200, revenue=400, base_expense=200,
                                base_revenue=400, net_euro_balance=1000)
    MonthlyEntry.objects.create(account=a2, month=month, net_balance=0, expense=0, revenue=0)
    MonthlyEntry.objects.create(account=a3, month=month, net_balance=0, expense=0, revenue=0)
    MonthlyEntry.objects.create(account=a4, month=month, net_balance=0, expense=0, revenue=0)

    print("✅ Demo seed data regenerated.")


def base_context(request, current_month: str, active_tab: ActiveTab = "movement") -> DashboardContext:
    accounts: list[AccountView] = get_accounts_details_for_month(current_month)

    totals: Totals = {
        "revenue": "€400.00",
        "expense": "€200.00",
        "pnl": "€200.00",
        "net_worth": "€1,000.00",
    }

    return {
        "accounts": accounts,
        "totals": totals,
        "active_tab": active_tab,
        "current_month": current_month,
    }
