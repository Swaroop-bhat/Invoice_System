from pydantic import BaseModel, Field, validator
from datetime import date
from typing import List, Optional
from enum import Enum
from app.models.invoice import InvoiceStatus
from datetime import datetime

class InvoiceStatusOut(str, Enum):
    PENDING = "pending"
    PAID = "paid"
    VOID = "void"

class InvoiceCreate(BaseModel):
    amount: float = Field(..., gt=0)
    due_date: date = Field(..., description="Due date for payment")

class InvoicePayment(BaseModel):
    amount: float = Field(..., gt=0)

class OverdueProcess(BaseModel):
    late_fee: float = Field(..., gt=0)
    overdue_days: int = Field(..., gt=0)
    
class InvoiceUpdate(BaseModel):
    amount: Optional[float] = None
    due_date: Optional[str] = None

class DeleteResponse(BaseModel):
    success: bool
    message: Optional[str] = None

class InvoiceResponse(BaseModel):
    id: str
    amount: float
    paid_amount: float
    due_date: str
    status: InvoiceStatusOut
    created_at: str

    @validator('due_date', 'created_at', pre=True)
    def format_date(cls, v):
        if isinstance(v, date):
            return v.isoformat()
        return v

    class Config:
        from_attributes = True

class InvoiceListResponse(BaseModel):
    invoices: List[InvoiceResponse]

class OverdueProcessResponse(BaseModel):
    processed: int
    created_invoices: List[str]
