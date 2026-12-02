"""
SmartBudgetTracker - A personal budget tracking application
FastAPI backend with SQLite storage
"""

from fastapi import FastAPI, Request, Form, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
import sqlite3
import math
from datetime import datetime
from pathlib import Path

app = FastAPI(title="SmartBudgetTracker")
templates = Jinja2Templates(directory="templates")

DB_PATH = Path("budget.db")


def get_db():
    """Get database connection with row factory enabled"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Initialize database schema"""
    conn = get_db()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL,
            category TEXT NOT NULL,
            amount REAL NOT NULL,
            description TEXT DEFAULT ''
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS budgets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            month TEXT UNIQUE NOT NULL,
            amount REAL NOT NULL
        )
    """)
    conn.commit()
    conn.close()


# Initialize on startup
init_db()


@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    """Main page with transaction list and forms"""
    conn = get_db()
    transactions = conn.execute(
        "SELECT * FROM transactions ORDER BY date DESC"
    ).fetchall()
    budgets = conn.execute("SELECT * FROM budgets ORDER BY month DESC").fetchall()
    conn.close()
    today = datetime.now().strftime("%Y-%m-%d")
    return templates.TemplateResponse(
        "index.html", {
            "request": request,
            "transactions": transactions,
            "budgets": budgets,
            "today": today
        }
    )


@app.post("/add-transaction")
async def add_transaction(
    date: str = Form(...),
    category: str = Form(...),
    amount: float = Form(...),
    description: str = Form("")
):
    """Add a new transaction"""
    try:
        datetime.strptime(date, "%Y-%m-%d")
    except ValueError:
        raise HTTPException(status_code=422, detail="date must use YYYY-MM-DD format")
    category = category.strip()
    if not category:
        raise HTTPException(status_code=422, detail="category must not be empty")
    if not math.isfinite(amount):
        raise HTTPException(status_code=422, detail="amount must be a finite number")

    conn = get_db()
    conn.execute(
        "INSERT INTO transactions (date, category, amount, description) VALUES (?, ?, ?, ?)",
        (date, category, amount, description)
    )
    conn.commit()
    conn.close()
    return RedirectResponse("/", status_code=303)


@app.post("/edit-budget")
async def edit_budget(month: str = Form(...), amount: float = Form(...)):
    """Create or update monthly budget"""
    try:
        datetime.strptime(month, "%Y-%m")
    except ValueError:
        raise HTTPException(status_code=422, detail="month must use YYYY-MM format")
    if not math.isfinite(amount) or amount < 0:
        raise HTTPException(status_code=422, detail="budget amount must be a finite, non-negative number")

    conn = get_db()
    conn.execute(
        "INSERT OR REPLACE INTO budgets (month, amount) VALUES (?, ?)",
        (month, amount)
    )
    conn.commit()
    conn.close()
    return RedirectResponse("/", status_code=303)


@app.get("/summary/{month}")
async def monthly_summary(request: Request, month: str):
    """Show summary for a specific month (YYYY-MM format)"""
    conn = get_db()

    # Get transactions for this month
    transactions = conn.execute(
        "SELECT * FROM transactions WHERE strftime('%Y-%m', date) = ? ORDER BY date",
        (month,)
    ).fetchall()

    # Get budget for this month
    budget = conn.execute(
        "SELECT * FROM budgets WHERE month = ?", (month,)
    ).fetchone()

    # Calculate totals
    income = sum(t["amount"] for t in transactions if t["amount"] > 0)
    expenses = sum(abs(t["amount"]) for t in transactions if t["amount"] < 0)
    remaining = income - expenses
    budget_amount = budget["amount"] if budget else 0
    remaining_budget = budget_amount - expenses if budget else 0

    conn.close()

    return templates.TemplateResponse(
        "summary.html",
        {
            "request": request,
            "month": month,
            "transactions": transactions,
            "income": income,
            "expenses": expenses,
            "remaining": remaining,
            "budget_amount": budget_amount,
            "remaining_budget": remaining_budget,
        }
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
