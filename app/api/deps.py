from fastapi import Depends
from app.db.repositories.invoice_repository import InvoiceRepository
from app.services.invoice_services import InvoiceBusiness
import threading

class SingletonMeta(type):
    _instances = {}
    _lock = threading.Lock()
    
    def __call__(cls, *args, **kwargs):
        if cls not in cls._instances:
            with cls._lock:
                if cls not in cls._instances:
                    cls._instances[cls] = super().__call__(*args, **kwargs)
        return cls._instances[cls]

class SingletonInvoiceRepository(InvoiceRepository, metaclass=SingletonMeta):
    pass

def get_repository() -> InvoiceRepository:
    return SingletonInvoiceRepository()

def get_business_service(repo: InvoiceRepository = Depends(get_repository)) -> InvoiceBusiness:
    return InvoiceBusiness(repo)
