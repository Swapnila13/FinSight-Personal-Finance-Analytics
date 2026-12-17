"""STEP 3 - Run every SQL query in sql/queries.sql and save each result as a CSV."""

import pandas as pd

from config import QUERY_RESULTS_DIR
from db import get_connection, read_df
from sql_utils import load_queries


def main():
    QUERY_RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    queries = load_queries()
    pd.set_option("display.width", 200)
    pd.set_option("display.max_columns", 20)

    conn = get_connection()
    try:
        for name, sql in queries.items():
            result = read_df(conn, sql)
            result.to_csv(QUERY_RESULTS_DIR / f"{name}.csv", index=False)
            print(f"\n=== {name} ({len(result)} rows) ===")
            print(result.head(8).to_string(index=False))
    finally:
        conn.close()

    print(f"\nSaved {len(queries)} result files to {QUERY_RESULTS_DIR}")


if __name__ == "__main__":
    main()