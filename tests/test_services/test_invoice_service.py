import pytest
from datetime import date, timedelta
from unittest.mock import MagicMock, Mock, patch
from app.services.invoice_services import InvoiceBusiness
from app.db.repositories.invoice_repository import InvoiceRepository
from app.models.invoice import Invoice, InvoiceStatus

@pytest.fixture
def mock_repo():
    return MagicMock(spec=InvoiceRepository)

@pytest.fixture
def business_service(mock_repo):
    return InvoiceBusiness(mock_repo)

class TestInvoiceBusiness:    
    def test_create_invoice_invalid_amount(self, business_service):
        with pytest.raises(ValueError, match="Amount must be positive"):
            business_service.create_invoice(-10.0, "2026-03-01")

    def test_create_invoice_valid_amount(self, business_service, mock_repo):
        expected_invoice = Invoice(id="new123", amount=500.0, due_date=date(2026, 3, 1))
        mock_repo.create.return_value = expected_invoice
        
        result = business_service.create_invoice(500.0, "2026-03-01")
        
        mock_repo.create.assert_called_once()
        assert result.amount == 500.0

    def test_get_invoice_found(self, business_service, mock_repo):
        sample_invoice = Mock()
        sample_invoice.id = "test123"
        mock_repo.get_by_id.return_value = sample_invoice
        
        result = business_service.get_invoice("test123")
        
        mock_repo.get_by_id.assert_called_once_with("test123")
        assert result == sample_invoice

    def test_get_invoice_not_found(self, business_service, mock_repo):
        mock_repo.get_by_id.return_value = None
        
        result = business_service.get_invoice("missing")
        
        assert result is None

    def test_get_all_invoices(self, business_service, mock_repo):
        mock_invoices = [Mock(), Mock()]
        mock_repo.get_all.return_value = mock_invoices
        
        result = business_service.get_all_invoices()
        
        mock_repo.get_all.assert_called_once_with(None)
        assert len(result) == 2

    def test_add_payment_full(self, business_service, mock_repo):
        invoice_mock = Mock()
        invoice_mock.id = "test123"
        invoice_mock.amount = 1000.0
        invoice_mock.paid_amount = 0.0
        invoice_mock.status = InvoiceStatus.PENDING
        invoice_mock.remaining_amount = 1000.0
        
        mock_repo.get_by_id.return_value = invoice_mock
        mock_repo.update.return_value = True
        
        result, error = business_service.add_payment("test123", 1000.0)
        
        mock_repo.get_by_id.assert_called_once_with("test123")
        mock_repo.update.assert_called_once()
        assert error is None
        assert result == invoice_mock

    def test_add_payment_partial(self, business_service, mock_repo):
        invoice_mock = Mock()
        invoice_mock.id = "test123"
        invoice_mock.amount = 1000.0
        invoice_mock.paid_amount = 0.0
        invoice_mock.status = InvoiceStatus.PENDING
        invoice_mock.remaining_amount = 1000.0
        
        mock_repo.get_by_id.return_value = invoice_mock
        mock_repo.update.return_value = True
        
        result, error = business_service.add_payment("test123", 500.0)
        
        assert error is None
        mock_repo.update.assert_called_once()
        assert result == invoice_mock

    def test_add_payment_invoice_not_found(self, business_service, mock_repo):
        mock_repo.get_by_id.return_value = None
        
        result, error = business_service.add_payment("missing", 100.0)
        
        assert result is None
        assert error == "Invoice not found"

    def test_add_payment_invalid_amount(self, business_service, mock_repo):
        invoice_mock = Mock()
        invoice_mock.status = InvoiceStatus.PENDING
        mock_repo.get_by_id.return_value = invoice_mock
        
        result, error = business_service.add_payment("test123", -50.0)
        
        assert result is None
        assert error == "Payment amount must be positive"


    def test_add_payment_non_pending(self, business_service, mock_repo):
        invoice_mock = Mock()
        invoice_mock.status = InvoiceStatus.PAID
        mock_repo.get_by_id.return_value = invoice_mock
        
        result, error = business_service.add_payment("test123", 100.0)
        
        assert result is None
        assert error == f"Invoice status is {InvoiceStatus.PAID}"

    def test_process_overdue_valid(self, business_service, mock_repo):
        """Valid overdue processing"""
        mock_overdue = Mock()
        mock_overdue.configure_mock(
            is_overdue=True,
            is_partially_paid=False,
            due_date=date(2026, 1, 1),
            remaining_amount=0,
            amount=1000
        )
        mock_repo.get_pending_overdue.return_value = [mock_overdue]
        
        result_count, result_ids = business_service.process_overdue(10.0, 5)
        
        assert result_count == 1
        mock_repo.update.assert_called()
        mock_repo.create.assert_called()

    def test_process_overdue_invalid_params(self, business_service):
        with pytest.raises(ValueError, match="Late fee and overdue days must be positive"):
            business_service.process_overdue(-10.0, 5)

class TestInvoiceBusinessIntegration:    
    def test_full_flow_create_pay_list(self):
        repo = InvoiceRepository()
        service = InvoiceBusiness(repo)
        
        invoice = service.create_invoice(1000.0, "2026-03-01")
        all_invoices = service.get_all_invoices()
        result, error = service.add_payment(invoice.id, 500.0)
        
        assert len(all_invoices) == 1
        assert result.paid_amount == 500.0

    def test_overdue_processing(self):
        repo = InvoiceRepository()
        service = InvoiceBusiness(repo)
        
        overdue_date = date.today() - timedelta(days=10)
        overdue_inv = Invoice(id="overdue1", amount=1000.0, due_date=overdue_date)
        repo.create(overdue_inv)
        
        count, new_ids = service.process_overdue(50.0, 5)
        assert count == 1
