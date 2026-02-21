from datetime import date, timedelta
from typing import List, Tuple, Optional
from app.models.invoice import Invoice, InvoiceStatus
from app.db.repositories.invoice_repository import InvoiceRepository
from app.utils.date_utils import parse_date
from app.core.logging import log_debug, log_info, log_error, log_warning
import time

class InvoiceBusiness:
    def __init__(self, repo: InvoiceRepository):
        self.repo = repo
        log_info("InvoiceBusiness initialized")

    async def create_invoice(self, amount: float, due_date_str: str) -> Invoice:
        log_debug(f"Service: Creating invoice: amount={amount}, due_date={due_date_str}")
        
        if amount <= 0:
            log_error(f"Invalid amount: {amount}")
            raise ValueError("Amount must be positive")
            
        due_date = parse_date(due_date_str)
        
        '''
        Due date cannot be a past date check
        if due_date < date.today():
            log_warning(f"Past due date: {due_date}")
        ''' 
        
        invoice = Invoice(id="", amount=amount, due_date=due_date)
        data = await self.repo.create(invoice)
        return data

    async def get_invoice(self, invoice_id: str) -> Optional[Invoice]:
        log_debug(f"Service: Get invoice {invoice_id}")
        data = await self.repo.get_by_id(invoice_id)
        return data

    async def get_all_invoices(self, status: Optional[InvoiceStatus] = None) -> List[Invoice]:
        log_debug(f"Service: Get all invoices, status={status}")
        data = await self.repo.get_all(status)
        return data

    async def add_payment(self, invoice_id: str, payment_amount: float) -> Tuple[Optional[Invoice], Optional[str]]:
        log_debug(f"Service: add payment: {payment_amount} for invoice {invoice_id}")
        
        invoice = await self.repo.get_by_id(invoice_id)
        if not invoice:
            log_error(f"Invoice not found: {invoice_id}")
            return None, "Invoice not found"

        if invoice.status != InvoiceStatus.PENDING:
            log_error(f"Cannot pay non-pending invoice: {invoice.status}")
            return None, f"Invoice status is {invoice.status}"

        if payment_amount <= 0:
            log_error(f"Invalid payment amount: {payment_amount}")
            return None, "Payment amount must be positive"

        invoice.paid_amount += payment_amount

        if invoice.remaining_amount <= 0:
            invoice.mark_paid()
            self.repo.update(invoice)
            log_debug(f"Invoice fully paid: {invoice_id}")
            return invoice, None
        else:
            self.repo.update(invoice)
            log_debug(f"Partial payment: {payment_amount} on {invoice_id}")
            return invoice, None

    async def process_overdue(self, late_fee: float, overdue_days: int) -> Tuple[int, List[str]]:
        log_debug(f"Service: Processing overdue: late_fee={late_fee}, days={overdue_days}")
        
        if late_fee <= 0 or overdue_days <= 0:
            log_error("Invalid overdue params")
            raise ValueError("Late fee and overdue days must be positive")

        overdue_invoices = await self.repo.get_pending_overdue()
        
        if len(overdue_invoices)== 0:
            log_error(f"No invoice overdue to process")
        
        cutoff_date = date.today() - timedelta(days=overdue_days)
        processed_count = 0
        new_invoice_ids = []

        for invoice in overdue_invoices:
            if invoice.due_date <= cutoff_date:
                if invoice.is_partially_paid:
                    invoice.mark_paid()
                    new_amount = invoice.remaining_amount + late_fee
                else:
                    invoice.mark_void()
                    new_amount = invoice.amount + late_fee

                self.repo.update(invoice)
                
                new_due_date = date.today() + timedelta(days=overdue_days)
                new_invoice = Invoice(id="", amount=new_amount, due_date=new_due_date)
                new_invoice = self.repo.create(new_invoice)
                new_invoice_ids.append(new_invoice.id)
                processed_count += 1

        log_info(f"Processed {processed_count} overdue invoices")
        return processed_count, new_invoice_ids
    
    
    async def update_invoice(self, invoice_id: str, update_data: dict) -> Tuple[Optional[Invoice], Optional[str]]:
        log_debug(f"Service: Updating invoice: {invoice_id}")
        
        invoice = await self.repo.get_by_id(invoice_id)
        if not invoice:
            return False, "Invoice not found"
        
        if 'amount' in update_data and update_data['amount'] > 0:
            old_amount = invoice.amount
            invoice.amount = update_data['amount']
        
        if 'due_date' in update_data:
            invoice.due_date = parse_date(update_data['due_date'])
        
        status, invoice  = await self.repo.update(invoice)
        if status != True:
            log_error("Service: Update invoice failed")
            return False, invoice
        
        log_debug("Service: Update Invoice Successful")
        return True, invoice
    

    async def delete_invoice(self, invoice_id: str) -> Tuple[bool, Optional[str]]:
        log_debug(f"Service: Deleting invoice: {invoice_id}")
        
        invoice = await self.repo.get_by_id(invoice_id)
        if not invoice:
            return False, "Invoice not found"
        
        status, msg = await self.repo.delete_invoice(invoice_id)
        if status != True:
            log_error("Service: Delete Invoice failed")
        
        log_debug("Service: Delete Invoice Successful")
        return True, msg

