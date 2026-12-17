"""STEP 4 - Prepare the files Power BI will read (powerbi/data/)."""
import shutil

from config import CLEAN_FILE, POWERBI_DIR
from db import get_connection, read_df
from sql_utils import load_queries


def main():
    POWERBI_DIR.mkdir(parents=True, exist_ok=True)
    queries = load_queries()

    shutil.copy(CLEAN_FILE, POWERBI_DIR / "transactions.csv")
    conn = get_connection()
    try:
        for name in ("monthly_summary", "category_spending"):
            read_df(conn, queries[name]).to_csv(POWERBI_DIR / f"{name}.csv", index=False)
    finally:
        conn.close()

    print("Power BI files ready:")
    for f in sorted(POWERBI_DIR.glob("*.csv")):
        print("  ", f.name)


if __name__ == "__main__":
    main()