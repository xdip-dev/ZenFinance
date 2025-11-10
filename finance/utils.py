from datetime import datetime

def base_context(request, active_tab="movement"):
    """Contexte commun pour toutes les vues ZenFinance."""
    current_month = request.GET.get("month") or datetime.now().strftime("%Y-%m")

    accounts = [
        {"id": 1, "name": "John Doe - Checking (EUR)"},
        {"id": 2, "name": "John Doe - Savings (EUR)"},
        {"id": 3, "name": "John Doe - Stocks (USD)"},
        {"id": 4, "name": "Jane Doe - Checking (GBP)"},
    ]

    totals = {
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