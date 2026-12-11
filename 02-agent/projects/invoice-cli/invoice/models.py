"""Data types for invoices."""

from dataclasses import dataclass, field
from decimal import Decimal
from typing import List


@dataclass
class LineItem:
    description: str
    quantity: int
    unit_price: Decimal  # excluding VAT
    vat_rate: Decimal  # e.g. Decimal("0.25")

    @property
    def net(self) -> Decimal:
        return self.unit_price * self.quantity


@dataclass
class Invoice:
    customer: str
    currency: str = "SEK"
    lines: List[LineItem] = field(default_factory=list)
