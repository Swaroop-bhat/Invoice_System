from fastapi import APIRouter, Depends, HTTPException, status
from app.api.deps import get_business_service
from app.services.invoice_services import InvoiceBusiness
from app.schemas.invoice import (
    InvoicePayment, InvoiceResponse, OverdueProcess, OverdueProcessResponse
)
from app.core.logging import log_debug, log_info, log_error, log_warning

router = APIRouter(prefix="/invoices", tags=["payments"])

@router.post("/{invoice_id}/payments", response_model=InvoiceResponse)
async def make_payment(
    invoice_id: str,
    payment_data: InvoicePayment,
    service: InvoiceBusiness = Depends(get_business_service)
):
    log_debug(f"Fastapi make payment requested")
    invoice, error_msg = await service.add_payment(invoice_id, payment_data.amount)
    if error_msg:
        raise HTTPException(status_code=400, detail=error_msg)
    return invoice

@router.post("/process-overdue", response_model=OverdueProcessResponse)
async def process_overdue(
    overdue_data: OverdueProcess,
    service: InvoiceBusiness = Depends(get_business_service)
):
    log_debug(f"Fastapi process overdue requested")
    try:
        processed_count, new_ids = await service.process_overdue(
            overdue_data.late_fee, 
            overdue_data.overdue_days
        )
        return OverdueProcessResponse(
            processed=processed_count,
            created_invoices=new_ids
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
