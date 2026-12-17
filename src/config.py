"""Central place for file paths and the category rules used by the project."""
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

RAW_FILE = ROOT / "data" / "raw" / "personal_transactions_raw.xlsx"
CLEAN_FILE = ROOT / "data" / "processed" / "transactions_clean.csv"
SCHEMA_FILE = ROOT / "sql" / "00_schema.sql"

SQL_FILE = ROOT / "sql" / "queries.sql"
OUTPUT_DIR = ROOT / "outputs"
QUERY_RESULTS_DIR = OUTPUT_DIR / "query_results"
REPORT_FILE = OUTPUT_DIR / "cleaning_report.txt"
POWERBI_DIR = ROOT / "powerbi" / "data"

# Some categories mean the same thing as another category -> merge them.
CATEGORY_FIX = {
    "Food & Dining": "Restaurants",
    "Entertainment": "Movies & Dvds",
}

# Broader groups so the dashboard shows a few clear "major categories".
CATEGORY_GROUP = {
    "Mortgage & Rent": "Housing",
    "Home Improvement": "Housing",
    "Utilities": "Bills & Utilities",
    "Mobile Phone": "Bills & Utilities",
    "Internet": "Bills & Utilities",
    "Television": "Bills & Utilities",
    "Groceries": "Food & Drink",
    "Restaurants": "Food & Drink",
    "Fast Food": "Food & Drink",
    "Coffee Shops": "Food & Drink",
    "Alcohol & Bars": "Food & Drink",
    "Gas & Fuel": "Transport & Auto",
    "Auto Insurance": "Transport & Auto",
    "Shopping": "Shopping",
    "Electronics & Software": "Shopping",
    "Movies & Dvds": "Entertainment",
    "Music": "Entertainment",
    "Haircut": "Personal Care",
    "Paycheck": "Income",
    "Credit Card Payment": "Transfer",
}

# A credit-card payment moves money between your own accounts.
# It is NOT spending and NOT income, so it is labelled "Transfer".
TRANSFER_CATEGORY = "Credit Card Payment"

# ---- MySQL connection -----------------------------------------------------
# Change these if your MySQL setup is different. The password is NOT stored in
# any file: set the MYSQL_PASSWORD environment variable, or you will be asked
# for it when you run the scripts.
MYSQL_HOST = os.getenv("MYSQL_HOST", "localhost")
MYSQL_PORT = int(os.getenv("MYSQL_PORT", "3306"))
MYSQL_USER = os.getenv("MYSQL_USER", "root")
MYSQL_DATABASE = os.getenv("MYSQL_DATABASE", "finsight")
