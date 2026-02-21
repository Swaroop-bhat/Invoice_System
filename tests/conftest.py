import pytest
from unittest.mock import MagicMock
from app.db.repositories.invoice_repository import InvoiceRepository
from app.services.invoice_services import InvoiceBusiness

@pytest.fixture
def mock_repo():
    return MagicMock(spec=InvoiceRepository)

@pytest.fixture
def business_service(mock_repo):
    return InvoiceBusiness(mock_repo)

@pytest.fixture
def real_repo():
    return InvoiceRepository()
