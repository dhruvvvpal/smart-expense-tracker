import csv
import sqlite3
from datetime import datetime
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "output"

DB_FILE = OUTPUT_DIR / "expenses.db"
CSV_INPUT = DATA_DIR / "sample_expenses.csv"
REPORT_OUTPUT = OUTPUT_DIR / "monthly_report.csv"
ERROR_LOG = OUTPUT_DIR / "skipped_rows.txt"

CATEGORY_RULES = {
    "Food & Dining": ["swiggy", "zomato", "canteen", "cafe", "restaurant", "dominos"],
    "Subscriptions": ["spotify", "netflix", "youtube", "prime", "icloud", "notion"],
    "Transport": ["uber", "ola", "rapido", "metro", "fuel", "petrol"],
    "Shopping": ["amazon", "flipkart", "myntra", "mall"],
    "Utilities": ["electricity", "bescom", "wifi", "jio", "airtel", "recharge"],
}


def init_db():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(DB_FILE) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                tx_date TEXT NOT NULL,
                description TEXT NOT NULL,
                amount REAL NOT NULL,
                category TEXT NOT NULL,
                UNIQUE(tx_date, description, amount)
            )
        """)


def categorize(description: str) -> str:
    lower_desc = description.lower()
    for category, keywords in CATEGORY_RULES.items():
        if any(word in lower_desc for word in keywords):
            return category
    return "Other"


def log_skipped(row_num: int, reason: str, raw_row: dict):
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(ERROR_LOG, "a", encoding="utf-8") as f:
        f.write(f"[{ts}] Row {row_num} skipped ({reason}): {raw_row}\n")


def ingest_csv(filepath: str):
    inserted = 0
    duplicates = 0
    skipped = 0

    with sqlite3.connect(DB_FILE) as conn, open(filepath, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row_num, row in enumerate(reader, start=2):
            raw_date = (row.get("date") or "").strip()
            raw_desc = " ".join((row.get("description") or "").split())  # clean extra spaces
            raw_amt = (row.get("amount") or "").strip()

            # Validate required fields
            try:
                datetime.strptime(raw_date, "%Y-%m-%d")
                amount = float(raw_amt)
                if not raw_desc or amount <= 0:
                    raise ValueError("Empty description or non-positive amount")
            except ValueError as e:
                log_skipped(row_num, str(e), row)
                skipped += 1
                continue

            # Normalize casing so duplicate detection works reliably
            clean_desc = raw_desc.lower()
            category = categorize(clean_desc)

            try:
                conn.execute(
                    "INSERT INTO transactions (tx_date, description, amount, category) "
                    "VALUES (?, ?, ?, ?)",
                    (raw_date, clean_desc, amount, category),
                )
                inserted += 1
            except sqlite3.IntegrityError:
                duplicates += 1

    print(f"Import complete -> Inserted: {inserted} | Duplicates blocked: {duplicates} | Bad rows logged: {skipped}")


def generate_report():
    with sqlite3.connect(DB_FILE) as conn:
        rows = conn.execute(
            "SELECT category, COUNT(*), ROUND(SUM(amount), 2) "
            "FROM transactions GROUP BY category ORDER BY SUM(amount) DESC"
        ).fetchall()

        total = conn.execute("SELECT ROUND(COALESCE(SUM(amount), 0), 2) FROM transactions").fetchone()[0]

        subs = conn.execute(
            "SELECT description, COUNT(*), amount FROM transactions "
            "WHERE category = 'Subscriptions' GROUP BY description, amount"
        ).fetchall()

    print("\n=== SPENDING SUMMARY ===")
    for cat, count, amt in rows:
        pct = (amt / total * 100) if total else 0
        print(f"{cat:<16} | {count:>2} txns | INR {amt:>8.2f} ({pct:.1f}%)")
    print("-" * 48)
    print(f"{'TOTAL':<16} |         | INR {total:>8.2f}")

    print("\n=== DETECTED SUBSCRIPTIONS ===")
    if not subs:
        print("None detected yet.")
    for desc, count, amt in subs:
        flag = " (recurring)" if count > 1 else ""
        print(f"- {desc.title()}: INR {amt:.2f} x {count}{flag}")

    with open(REPORT_OUTPUT, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["Category", "Transaction Count", "Total Amount (INR)"])
        writer.writerows(rows)
    print(f"\nExported summary to {REPORT_OUTPUT}")


if __name__ == "__main__":
    init_db()
    ingest_csv(CSV_INPUT)
    generate_report()