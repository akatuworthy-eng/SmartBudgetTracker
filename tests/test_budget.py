"""
Tests for SmartBudgetTracker API
Uses temp DB to avoid polluting shared state
"""

import sys
import pytest
import tempfile
import os
from pathlib import Path
from unittest.mock import patch

# Add parent directory to path so we can import main
sys.path.insert(0, str(Path(__file__).parent.parent))

from fastapi.testclient import TestClient


@pytest.fixture
def client(tmp_path):
    """Create test client with temporary database"""
    db_path = tmp_path / "test_budget.db"

    # Patch the DB_PATH before importing
    with patch("main.DB_PATH", db_path):
        import main
        main.DB_PATH = db_path
        main.init_db()

        from main import app
        with TestClient(app) as c:
            yield c


def test_add_transaction(client):
    """Test adding a transaction"""
    response = client.post(
        "/add-transaction",
        data={
            "date": "2024-01-15",
            "category": "food",
            "amount": -50.00,
            "description": "Groceries"
        },
        follow_redirects=False
    )
    assert response.status_code == 303  # Redirect after POST


def test_add_income(client):
    """Test adding income (positive amount)"""
    response = client.post(
        "/add-transaction",
        data={
            "date": "2024-01-01",
            "category": "income",
            "amount": 3000.00,
            "description": "Salary"
        },
        follow_redirects=False
    )
    assert response.status_code == 303


def test_summary_includes_transactions(client):
    """Test that summary reflects added transactions"""
    # Add income
    client.post(
        "/add-transaction",
        data={
            "date": "2024-01-01",
            "category": "income",
            "amount": 3000.00,
            "description": "Salary"
        }
    )

    # Add expense
    client.post(
        "/add-transaction",
        data={
            "date": "2024-01-15",
            "category": "food",
            "amount": -150.00,
            "description": "Groceries"
        }
    )

    # Check summary
    response = client.get("/summary/2024-01")
    assert response.status_code == 200
    assert b"3000.00" in response.content  # Income shown
    assert b"150.00" in response.content   # Expense shown
    assert b"2850.00" in response.content  # Remaining


def test_budget_tracking(client):
    """Test budget creation and tracking"""
    # Set budget
    response = client.post(
        "/edit-budget",
        data={
            "month": "2024-01",
            "amount": 2000.00
        },
        follow_redirects=False
    )
    assert response.status_code == 303

    # Add some expenses
    client.post(
        "/add-transaction",
        data={
            "date": "2024-01-10",
            "category": "bills",
            "amount": -500.00,
            "description": "Electric"
        }
    )

    client.post(
        "/add-transaction",
        data={
            "date": "2024-01-20",
            "category": "food",
            "amount": -200.00,
            "description": "Dining"
        }
    )

    # Check summary shows budget info
    response = client.get("/summary/2024-01")
    assert response.status_code == 200
    assert b"2000.00" in response.content  # Budget amount
    assert b"1300.00" in response.content  # Budget left (2000 - 700)


def test_main_page_loads(client):
    """Test main page loads successfully"""
    response = client.get("/")
    assert response.status_code == 200
    assert b"SmartBudgetTracker" in response.content


def test_monthly_summary_page(client):
    """Test monthly summary page loads"""
    response = client.get("/summary/2024-01")
    assert response.status_code == 200
    assert b"2024-01" in response.content


def test_add_transaction_rejects_invalid_date(client):
    response = client.post(
        "/add-transaction",
        data={"date": "not-a-date", "category": "food", "amount": -10},
        follow_redirects=False,
    )
    assert response.status_code == 422


def test_add_transaction_rejects_non_finite_amount(client):
    response = client.post(
        "/add-transaction",
        data={"date": "2024-01-15", "category": "food", "amount": "nan"},
        follow_redirects=False,
    )
    assert response.status_code == 422


def test_edit_budget_rejects_negative_amount(client):
    response = client.post(
        "/edit-budget",
        data={"month": "2024-01", "amount": -100},
        follow_redirects=False,
    )
    assert response.status_code == 422
