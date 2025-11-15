from typing import TypedDict, List, Literal



class Totals(TypedDict):
    revenue: str
    expense: str
    pnl: str
    net_worth: str


class AccountView(TypedDict):
    id: int
    name: str
    balance_euro: float
    balance: float
    base_expenses: float
    base_revenues: float
    expenses: float
    revenues: float
    transfers_in: float
    transfers_out: float

ActiveTab = Literal["movement", "balance", "transfer"]

class DashboardContext(TypedDict):
    totals: Totals
    accounts: List[AccountView]
    active_tab: ActiveTab
    current_month: str  # format: "YYYY-MM"