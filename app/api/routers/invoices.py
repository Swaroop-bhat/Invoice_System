# from datetime import time
from typing import Optional
from enum import Enum
from fastapi import APIRouter, Depends, HTTPException, status
from app.api.deps import get_business_service
from app.services.invoice_services import InvoiceBusiness
from app.schemas.invoice import (
    DeleteResponse, InvoiceCreate, InvoiceResponse, InvoiceListResponse, InvoiceStatusOut, InvoiceUpdate
)
from app.core.logging import log_debug, log_info, log_error, log_warning
import time

router = APIRouter(prefix="/invoices", tags=["invoices"])

@router.post("/", response_model=InvoiceResponse, status_code=status.HTTP_201_CREATED)
async def create_invoice(
    invoice_data: InvoiceCreate,
    service: InvoiceBusiness = Depends(get_business_service)
):
    log_debug("Fastapi create invoice requested")
    try:
        invoice = await service.create_invoice(invoice_data.amount, invoice_data.due_date.isoformat())
        log_debug("Fastapi create invoice request successful")
        return invoice
    except ValueError as e:
        log_error("Fastapi create invoice request failed")
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/", response_model=InvoiceListResponse)
async def get_all_invoices(
    status: Optional[InvoiceStatusOut] = None,
    service: InvoiceBusiness = Depends(get_business_service)
):
    log_debug("Fastapi get all invoices requested")
    invoices = await service.get_all_invoices(status)
    return InvoiceListResponse(invoices=invoices)

@router.get("/{invoice_id}", response_model=InvoiceResponse)
async def get_invoice_by_id(
    invoice_id: str,
    service: InvoiceBusiness = Depends(get_business_service)
):
    log_debug("Fastapi get invoices by id requested")
    invoice = await service.get_invoice(invoice_id)
    if not invoice:
        raise HTTPException(status_code=404, detail="Invoice not found")
    return invoice

@router.put("/{invoice_id}", response_model=InvoiceResponse)
async def update_invoice(
    invoice_id: str,
    update_data: InvoiceUpdate,
    service: InvoiceBusiness = Depends(get_business_service)
):
    """Update existing invoice"""
    log_debug(f"FastAPI update invoice requested: {invoice_id}")
    
    status, result = await service.update_invoice(invoice_id, update_data.dict(exclude_unset=True))
    
    if status != True:
        log_error("Fastapi update invoice request failed")
        raise HTTPException(status_code=404 if "not found" in result else 400, detail=result)
    
    log_debug("Fastapi update invoice request successful")
    return result

@router.delete("/{invoice_id}", response_model=DeleteResponse)
async def delete_invoice(
    invoice_id: str,
    service: InvoiceBusiness = Depends(get_business_service)
):
    log_debug(f"FastAPI delete invoice requested: {invoice_id}")
    
    status, msg = await service.delete_invoice(invoice_id)
    
    if status != True:
        log_error("Fastapi delete invoice request failed")
        raise HTTPException(status_code=404 if "not found" in msg else 400, detail=msg)
    
    log_debug("Fastapi delete invoice request successful")
    return DeleteResponse(success=status, message=msg if status else "Delete failed")
