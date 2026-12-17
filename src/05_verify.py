"""STEP 5 - Test: check that the SQL answers match an independent Pandas calculation."""
import sys

import pandas as pd

from config import CLEAN_FILE
from db import get_connection, read_df
from sql_utils import load_queries

failures = []


def check(label, ok):
    print(("PASS  " if ok else "FAIL  ") + label)
    if not ok:
        failures.append(label)


def main():
    df = pd.read_csv(CLEAN_FILE)
    queries = load_queries()
    conn = get_connection()
    try:
        kpi = read_df(conn, queries["kpi_summary"]).iloc[0]
        monthly = read_df(conn, queries["monthly_summary"])
        cats = read_df(conn, queries["category_spending"])
        rows_in_db = int(read_df(conn, "SELECT COUNT(*) AS n FROM transactions").iloc[0, 0])
    finally:
        conn.close()

    income = df.loc[df["flow_type"] == "Income", "amount"].sum()
    expense = df.loc[df["flow_type"] == "Expense", "amount"].sum()

    check("Row count: MySQL table equals clean CSV", rows_in_db == len(df))
    check("Every row is Income, Expense or Transfer",
          df["flow_type"].isin(["Income", "Expense", "Transfer"]).all())
    check("No missing values in the clean file", int(df.isna().sum().sum()) == 0)
    check("Total income: SQL = Pandas", abs(kpi["total_income"] - income) < 0.01)
    check("Total expenses: SQL = Pandas", abs(kpi["total_expenses"] - expense) < 0.01)
    check("Savings = income - expenses", abs(kpi["total_savings"] - (income - expense)) < 0.01)
    check("Sum of monthly savings = total savings",
          abs(monthly["savings"].sum() - kpi["total_savings"]) < 0.05)
    check("Sum of category spending = total expenses",
          abs(cats["total_spent"].sum() - expense) < 0.05)
    check("Category shares add up to ~100%", abs(cats["pct_of_expenses"].sum() - 100) < 1)

    pandas_monthly = (df[df["flow_type"] == "Expense"].groupby("month_key")["amount"].sum().round(2))
    merged = monthly.set_index("month_key")["expenses"].sub(pandas_monthly).abs()
    check("Monthly expenses: SQL = Pandas for every month", bool((merged < 0.01).all()))

    print()
    if failures:
        print(f"{len(failures)} check(s) FAILED")
        sys.exit(1)
    print("All checks passed.")


if __name__ == "__main__":
    main()