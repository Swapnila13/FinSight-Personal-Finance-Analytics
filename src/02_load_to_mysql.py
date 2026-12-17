"""STEP 2 - Create the MySQL database + table and load the clean CSV into it."""
import sys

import mysql.connector
import pandas as pd

from config import CLEAN_FILE, MYSQL_DATABASE, SCHEMA_FILE
from db import get_connection


def main():
    # 1. Connect and create the database if it does not exist
    try:
        conn = get_connection(with_database=False)
    except mysql.connector.Error as error:
        print("\nCould not connect to MySQL. Please check that:")
        print("  1. MySQL Server is installed and running (Windows: Services -> MySQL80 -> Start)")
        print("  2. The user / password are correct (settings are at the bottom of src/config.py)")
        print(f"\nTechnical detail: {error}")
        sys.exit(1)

    cursor = conn.cursor()
    cursor.execute(f"CREATE DATABASE IF NOT EXISTS `{MYSQL_DATABASE}`")
    cursor.execute(f"USE `{MYSQL_DATABASE}`")

    # 2. Create the table from sql/00_schema.sql
    lines = [l for l in SCHEMA_FILE.read_text(encoding="utf-8").splitlines()
             if not l.strip().startswith("--")]
    for statement in "\n".join(lines).split(";"):
        if statement.strip():
            cursor.execute(statement.strip())

    # 3. Load the clean data (dates stay as 'YYYY-MM-DD' text, which MySQL accepts for DATE)
    df = pd.read_csv(CLEAN_FILE)
    columns = list(df.columns)
    insert = (f"INSERT INTO transactions ({', '.join(columns)}) "
              f"VALUES ({', '.join(['%s'] * len(columns))})")
    rows = df.astype(object).where(df.notna(), None).values.tolist()
    cursor.executemany(insert, rows)
    conn.commit()

    cursor.execute("SELECT COUNT(*) FROM transactions")
    count = cursor.fetchone()[0]
    cursor.close()
    conn.close()
    print(f"Loaded {count} rows into MySQL table '{MYSQL_DATABASE}.transactions'")


if __name__ == "__main__":
    main()