import pytest
from datetime import date, timedelta
from app.db.repositories.invoice_repository import InvoiceRepository
from app.models.invoice import Invoice

class TestInvoiceRepository:
    def test_create_invoice(self):
        repo = InvoiceRepository()
        invoice = Invoice(id="", amount=100.0, due_date=date.today())
        result = repo.create(invoice)
        assert result.id != ""
        assert len(repo._invoices) == 1

    def test_get_by_id_found(self):
        repo = InvoiceRepository()
        invoice = repo.create(Invoice(id="test123", amount=100.0, due_date=date.today()))
        found = repo.get_by_id("test123")
        assert found.id == "test123"

    def test_get_by_id_not_found(self):
        repo = InvoiceRepository()
        found = repo.get_by_id("nonexistent")
        assert found is None

    def test_get_pending_overdue(self):
        repo = InvoiceRepository()
        overdue_date = date.today() - timedelta(days=5)
        repo.create(Invoice(id="overdue", amount=100.0, due_date=overdue_date))
        repo.create(Invoice(id="future", amount=100.0, due_date=date.today() + timedelta(days=1)))
        overdue = repo.get_pending_overdue()
        assert len(overdue) == 1
