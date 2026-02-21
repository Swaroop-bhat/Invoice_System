from dataclasses import dataclass, field
from datetime import date
from typing import Optional
from enum import Enum
import uuid

class InvoiceStatus(str, Enum):
    PENDING = "pending"
    PAID = "paid"
    VOID = "void"

@dataclass
class Invoice:
    id: str
    amount: float
    due_date: date
    paid_amount: float = 0.0
    status: InvoiceStatus = InvoiceStatus.PENDING
    created_at: date = field(default_factory=date.today)

    def __post_init__(self):
        if not self.id:
            self.id = str(uuid.uuid4())

    @property
    def remaining_amount(self) -> float:
        return max(0, self.amount - self.paid_amount)

    @property
    def is_overdue(self) -> bool:
        return self.due_date < date.today() and self.status == InvoiceStatus.PENDING

    @property
    def is_partially_paid(self) -> bool:
        return 0 < self.paid_amount < self.amount

    def mark_paid(self) -> None:
        self.status = InvoiceStatus.PAID
        self.paid_amount = self.amount

    def mark_void(self) -> None:
        self.status = InvoiceStatus.VOID
