import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

class TestInvoicesAPI:
    def test_create_invoice_success(self):
        response = client.post("/invoices/", json={
            "amount": 199.99,
            "due_date": "2026-03-20"
        })
        assert response.status_code == 201
        data = response.json()
        assert "id" in data
        assert data["amount"] == 199.99

    def test_list_invoices(self):
        client.post("/invoices/", json={"amount": 100.0, "due_date": "2026-03-20"})
        response = client.get("/invoices/")
        assert response.status_code == 200
        assert len(response.json()["invoices"]) >= 1
