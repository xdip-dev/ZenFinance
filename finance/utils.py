from datetime import datetime

from finance.types import DashboardContext, AccountDetail, Totals, ActiveTab



def base_context(request, active_tab: ActiveTab = "movement") -> DashboardContext:
    """Contexte commun pour toutes les vues ZenFinance."""
    current_month = request.GET.get("month") or datetime.now().strftime("%Y-%m")


    accounts: list[AccountDetail] = [
        {
            "id": 1,
            "name": "John Doe - Checking (EUR)",
            "balance": 1000.00,
            "expenses": 200.00,
            "revenues": 400.00,
            "transfers_in": 0.00,
            "transfers_out": 0.00,
        },
        {
            "id": 2,
            "name": "John Doe - Savings (EUR)",
            "balance": 0.00,
            "expenses": 0.00,
            "revenues": 0.00,
            "transfers_in": 0.00,
            "transfers_out": 0.00,
        },
        {
            "id": 3,
            "name": "John Doe - Stocks (USD)",
            "balance": 0.00,
            "expenses": 0.00,
            "revenues": 0.00,
            "transfers_in": 0.00,
            "transfers_out": 0.00,
        },
        {
            "id": 4,
            "name": "Jane Doe - Checking (GBP)",
            "balance": 0.00,
            "expenses": 0.00,
            "revenues": 0.00,
            "transfers_in": 0.00,
            "transfers_out": 0.00,
        },
    ]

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
