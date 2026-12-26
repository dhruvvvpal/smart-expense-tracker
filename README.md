# Smart Expense Tracker

A lightweight Python CLI tool that ingests expense transactions from CSV files into a local SQLite database, automatically categorizes spending using keyword rules, blocks duplicate entries, flags recurring subscriptions, and exports a monthly summary report.

## Features

- **Automatic Categorization**: Classifies transactions into `Food & Dining`, `Subscriptions`, `Transport`, `Shopping`, `Utilities`, or `Other` based on description keywords.
- **Duplicate Prevention**: Normalizes descriptions and enforces a `UNIQUE(tx_date, description, amount)` constraint in SQLite so re-running imports won't double-count expenses.
- **Data Validation & Error Logging**: Validates dates (`YYYY-MM-DD`), descriptions, and positive amounts; invalid rows are skipped and logged with timestamps to `output/skipped_rows.txt`.
- **Subscription Detection**: Identifies subscription transactions and flags recurring charges.
- **CSV Report Export**: Generates a category-wise spending summary in `output/monthly_report.csv` and prints a formatted breakdown to the console.
- **Zero External Dependencies**: Built entirely with Python's standard library (`csv`, `sqlite3`, `datetime`, `pathlib`).

## Project Structure

```text
smart-expense-tracker/
├── data/
│   └── sample_expenses.csv   # Sample input transactions
├── output/                   # Auto-created at runtime (gitignored)
│   ├── expenses.db           # SQLite database
│   ├── monthly_report.csv    # Exported category summary
│   └── skipped_rows.txt      # Log of invalid/skipped CSV rows
├── src/
│   └── expense_tracker.py    # Main ingestion & reporting script
├── .gitignore
└── README.md
```

## Prerequisites

- Python 3.8 or higher

## Usage

1. **Clone the repository**
   ```bash
   git clone https://github.com/<your-username>/smart-expense-tracker.git
   cd smart-expense-tracker
   ```

2. **Run the tracker**
   ```bash
   python src/expense_tracker.py
   ```

3. **Check the output**
   - Console displays import stats, spending summary by category, and detected subscriptions.
   - Generated files are saved inside `output/`:
     - `output/expenses.db`
     - `output/monthly_report.csv`
     - `output/skipped_rows.txt`

## Sample Input Format

`data/sample_expenses.csv`:
```csv
date,description,amount
2026-12-01,  SWIGGY*ORDER 8472  ,320
2026-12-02,spotify india monthly,119
2026-12-07,bad row missing price,
```

## Customization

To add or modify spending categories, edit the `CATEGORY_RULES` dictionary in `src/expense_tracker.py`:

```python
CATEGORY_RULES = {
    "Food & Dining": ["swiggy", "zomato", "canteen", "cafe", "restaurant", "dominos"],
    "Subscriptions": ["spotify", "netflix", "youtube", "prime", "icloud", "notion"],
    "Transport": ["uber", "ola", "rapido", "metro", "fuel", "petrol"],
    "Shopping": ["amazon", "flipkart", "myntra", "mall"],
    "Utilities": ["electricity", "bescom", "wifi", "jio", "airtel", "recharge"],
}
```

To use your own CSV file, replace `data/sample_expenses.csv` or update `CSV_INPUT` in `src/expense_tracker.py`.
