"""One mapping between signed statement activity and positive A5 amounts."""
from decimal import Decimal
from typing import NamedTuple


class TimingItem(NamedTuple):
    source: str
    sign: int
    label: str


RULES = {
    "unrecorded_bank_credit": TimingItem("bank", 1, "银收企未收"),
    "unrecorded_bank_debit": TimingItem("bank", -1, "银付企未付"),
    "deposit_in_transit": TimingItem("book", 1, "企收银未收"),
    "outstanding_check": TimingItem("book", -1, "企付银未付"),
}
BY_LABEL = {item.label: item for item in RULES.values()}


def adjusted_balances(book, bank, totals):
    """Apply each positive timing amount to the side where it was missing."""
    for label, amount in totals.items():
        item = BY_LABEL[label]
        if not isinstance(amount, Decimal) or not amount.is_finite() or amount < 0:
            raise ValueError(f"Invalid amount for {label}")
        if item.source == "bank":
            book += item.sign * amount
        else:
            bank += item.sign * amount
    return book, bank
