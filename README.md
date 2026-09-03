# SmartBudgetTracker

A personal budget tracking application built with FastAPI and SQLite. Track your income and expenses, set monthly budgets, and monitor your financial health with a clean, modern interface.

## Features

- **Transaction Management**: Add income (positive amounts) and expenses (negative amounts) with date, category, and description
- **Category Tracking**: Organize transactions by category (Food, Transport, Bills, Income, Entertainment, Shopping, Other)
- **Monthly Summaries**: View detailed breakdowns by month showing income, expenses, and remaining balance
- **Budget Planning**: Set monthly budgets and track how much you've spent vs. your limit
- **Persistent Storage**: All data saved to SQLite database (`budget.db`)
- **Clean UI**: Dark-themed, responsive interface built with vanilla CSS

## Quick Start

### Prerequisites
- Python 3.8+
- pip

### Installation

1. Clone the repository:
```bash
git clone https://github.com/akatuworthy-eng/SmartBudgetTracker.git
cd SmartBudgetTracker
```

2. Create and activate virtual environment:
```bash
python3 -m venv .venv
source .venv/bin/activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Run the application:
```bash
uvicorn main:app --reload
```

5. Open your browser to `http://localhost:8000`

## Usage

### Adding Transactions
1. Fill in the date, category, and amount
2. Use **positive amounts** for income (e.g., `3000` for salary)
3. Use **negative amounts** for expenses (e.g., `-50` for groceries)
4. Add an optional description
5. Click "Add Transaction"

### Setting Budgets
1. Select a month using the date picker
2. Enter your monthly budget amount
3. Click "Save Budget"
4. Click on any budget card to view that month's summary

### Viewing Summaries
- Click on any month in the "Monthly Budgets" section
- See total income, expenses, remaining balance, and budget status
- View all transactions for that specific month

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/` | Main dashboard with transaction list |
| POST | `/add-transaction` | Add a new transaction |
| POST | `/edit-budget` | Create or update monthly budget |
| GET | `/summary/{month}` | View monthly summary (YYYY-MM format) |

## Tech Stack

- **Backend**: Python 3, FastAPI
- **Database**: SQLite3 (via Python stdlib `sqlite3`)
- **Templating**: Jinja2
- **Server**: Uvicorn
- **Frontend**: Vanilla HTML/CSS/JS (no frameworks)

## Testing

Run the test suite:

```bash
# Install test dependencies (if not already)
pip install pytest httpx

# Run tests
pytest tests/
```

Tests use a temporary database to avoid affecting your data.

## Project Structure

```
SmartBudgetTracker/
├── main.py              # FastAPI application and routes
├── templates/
│   ├── index.html       # Main dashboard page
│   └── summary.html     # Monthly summary page
├── tests/
│   └── test_budget.py   # API tests
├── requirements.txt     # Python dependencies
├── .gitignore          # Git ignore rules
└── README.md           # This file
```

## License

MIT
