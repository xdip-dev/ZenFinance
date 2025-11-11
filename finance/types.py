from typing import TypedDict, List, Literal



class Totals(TypedDict):
    revenue: str
    expense: str
    pnl: str
    net_worth: str


class AccountDetail(TypedDict):
    id: int
    name: str
    balance: float
    expenses: float
    revenues: float
    transfers_in: float
    transfers_out: float

ActiveTab = Literal["movement", "balance", "transfer"]

class DashboardContext(TypedDict):
    totals: Totals
    accounts: List[AccountDetail]
    active_tab: ActiveTab
    current_month: str  # format: "YYYY-MM"