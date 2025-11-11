from dataclasses import dataclass
from typing import Optional

@dataclass
class SimpleEntry:
    balance: Optional[float] = None
    expense: Optional[float] = None
    revenue: Optional[float] = None
    internal_in: Optional[float] = None
    internal_out: Optional[float] = None

BASE_RATES = {
    ("RON", "EUR"): 0.20,
    ("EUR", "USD"): 1.1,
    ("USD", "RON"): 4.5,
}

def build_fx_table(pairs: dict[tuple[str, str], float]) -> dict[str, dict[str, float]]:
    table = {}
    for (a, b), rate in pairs.items():
        table.setdefault(a, {})[b] = rate
        table.setdefault(b, {})[a] = 1 / rate
    # ensure same-currency entries
    for c in table:
        table[c][c] = 1.0
    return table

FX_TABLE = build_fx_table(BASE_RATES)

def get_rate(from_currency: str, to_currency: str) -> float:
    try:
        return FX_TABLE[from_currency][to_currency]
    except KeyError:
        raise ValueError(f"Unknown currency pair: {from_currency}->{to_currency}")