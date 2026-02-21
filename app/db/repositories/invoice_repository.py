import asyncio
from typing import List, Optional
from app.models.invoice import Invoice, InvoiceStatus
from app.core.logging import log_debug, log_info, log_error, log_warning

class InvoiceRepository:
    def __init__(self):
        self._invoices: List[Invoice] = []
        log_info("InvoiceRepository initialized")

    async def create(self, invoice: Invoice) -> Invoice:
        log_debug(f"Repo: Creating invoice: amount={invoice.amount}")
        self._invoices.append(invoice)
        log_info(f"Invoice created: ID={invoice.id}")
        return invoice

    async def get_by_id(self, invoice_id: str) -> Optional[Invoice]:
        log_debug(f"Repo: Get invoice by id : {invoice_id}")
        invoice = None
        for inv in self._invoices:
            if inv.id == invoice_id:
                invoice = inv
                break
        if invoice:
            log_debug(f"Found invoice: {invoice.id}")
        else:
            log_debug(f"Invoice not found: {invoice_id}")
        return invoice

    async def get_all(self, status: Optional[InvoiceStatus] = None) -> List[Invoice]:
        log_debug(f"Repo: Fetching invoices, status={status}")
        result = []
        if status:
            for inv in self._invoices:
                if inv.status == status:
                    result.append(inv)
        else:
            result = self._invoices.copy()
        log_debug(f"Returning {len(result)} invoices")
        return result

    async def get_pending_overdue(self) -> List[Invoice]:
        log_debug("Repos: fetching pending overdue invoices")
        overdue = []
        for inv in self._invoices:
            if inv.is_overdue:
                overdue.append(inv)
        
        log_debug(f"Found {len(overdue)} overdue invoices")
        return overdue

    async def update(self, invoice: Invoice) -> bool:
        log_debug(f"Repos: Updating invoice: {invoice.id}")
        for i, existing in enumerate(self._invoices):
            if existing.id == invoice.id:
                self._invoices[i] = invoice
                log_info(f"Updated invoice: {invoice.id}, status={invoice.status}")
                return True,  invoice
        log_error(f"Invoice not found for update: {invoice.id}")
        return False, "Failed"

    async def delete_invoice(self, invoice_id: str) -> bool:
        log_debug(f"Repos: Deleting invoice: {invoice_id}")
        
        initial_len = len(self._invoices)
        self._invoices = [inv for inv in self._invoices if inv.id != invoice_id]
        
        deleted = len(self._invoices) < initial_len
        if deleted:
            log_info(f"Deleted invoice: {invoice_id}")
        else:
            log_error(f"Invoice not found: {invoice_id}")
            return False, "Delete invoice failed"
            
        log_debug("Repos: Delete invoice successful")
        return True, "Delete invoice successful"
