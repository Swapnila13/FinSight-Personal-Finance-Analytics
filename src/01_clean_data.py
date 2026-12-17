"""STEP 1 - Clean the raw transactions with Python, Pandas and NumPy.

What this script does (in order):
  1. Load the raw Excel file
  2. Tidy column names and text
  3. Check / handle missing values
  4. Check / remove duplicates
  5. Fix dates and build date columns
  6. Standardise categories and label every row Income / Expense / Transfer
  7. Save the clean CSV and a cleaning report with the REAL counts
"""
import numpy as np
import pandas as pd

from config import (CATEGORY_FIX, CATEGORY_GROUP, CLEAN_FILE, OUTPUT_DIR,
                    RAW_FILE, REPORT_FILE, TRANSFER_CATEGORY)

report = []


def say(message=""):
    print(message)
    report.append(message)


def main():
    # ---- 1. Load ---------------------------------------------------------
    df = pd.read_excel(RAW_FILE)
    raw_rows = len(df)
    say("FINSIGHT - DATA CLEANING REPORT")
    say("=" * 50)
    say(f"Raw file          : {RAW_FILE.name}")
    say(f"Rows x columns    : {df.shape[0]} x {df.shape[1]}")

    # ---- 2. Tidy column names and text -----------------------------------
    df.columns = df.columns.str.strip().str.lower().str.replace(" ", "_")
    df = df.rename(columns={"month": "month_raw"})  # keep it only to cross-check dates

    text_cols = ["description", "transaction_type", "category", "account_name"]
    for col in text_cols:
        df[col] = (df[col].str.strip()
                          .str.replace(r"\s+", " ", regex=True)
                          .replace("", np.nan))
    df["transaction_type"] = df["transaction_type"].str.lower()

    # ---- 3. Missing values -----------------------------------------------
    say("\n[1] MISSING VALUES")
    missing = df.isna().sum()
    say(f"Missing cells per column:\n{missing.to_string()}")
    say(f"Total missing cells: {int(missing.sum())}")

    df["amount"] = pd.to_numeric(df["amount"], errors="coerce")
    df["date"] = pd.to_datetime(df["date"], errors="coerce")

    # Rows we cannot analyse without these fields -> drop
    must_have = ["date", "amount", "transaction_type"]
    before = len(df)
    df = df.dropna(subset=must_have)
    say(f"Rows dropped (missing date / amount / type): {before - len(df)}")

    # Fields where a sensible placeholder is better than losing the row
    df["description"] = df["description"].fillna("Unknown")
    df["category"] = df["category"].fillna("Uncategorized")
    df["account_name"] = df["account_name"].fillna("Unknown")

    # Amounts: the sign is carried by transaction_type, so amounts must be positive
    negatives = int((df["amount"] < 0).sum())
    df["amount"] = df["amount"].abs().round(2)
    say(f"Negative amounts converted to positive: {negatives}")

    # ---- 4. Duplicates ----------------------------------------------------
    say("\n[2] DUPLICATES")
    before = len(df)
    df = df.drop_duplicates()
    say(f"Exact duplicate rows removed: {before - len(df)}")

    # Rows that share date + description + amount but differ in account / type
    similar = df.duplicated(subset=["date", "description", "amount"], keep=False)
    similar_rows = df[similar]
    all_transfers = bool((similar_rows["category"] == TRANSFER_CATEGORY).all())
    say(f"Rows sharing date + description + amount: {len(similar_rows)}")
    if len(similar_rows):
        say("  -> All are card payments: the checking account debit and the card "
            "credit of the same payment." if all_transfers else
            "  -> WARNING: some are not card payments, please review them.")
        say("  -> They are two sides of one transfer, not errors, so they are kept "
            "and labelled 'Transfer' (see step 4).")

    # ---- 5. Dates ----------------------------------------------------------
    say("\n[3] DATES")
    df["date"] = df["date"].dt.normalize()
    df["year"] = df["date"].dt.year
    df["month"] = df["date"].dt.month
    df["month_key"] = df["date"].dt.strftime("%Y-%m")
    df["month_start"] = df["date"].dt.to_period("M").dt.to_timestamp()
    df["month_name"] = df["date"].dt.strftime("%b %Y")
    df["day_of_week"] = df["date"].dt.day_name()

    mismatch = int((df["month_key"] != df["month_raw"]).sum())
    say(f"Date range        : {df['date'].min().date()} to {df['date'].max().date()}")
    say(f"Months covered    : {df['month_key'].nunique()}")
    say(f"Rows where the original 'Month' column disagrees with the date: {mismatch}")
    df = df.drop(columns=["month_raw"])  # redundant, we derive it from the date

    # ---- 6. Categories + Income / Expense / Transfer ---------------------
    say("\n[4] CATEGORIES")
    fixed = df["category"].isin(CATEGORY_FIX.keys())
    say(f"Rows with a duplicate-meaning category merged: {int(fixed.sum())}")
    for old, new in CATEGORY_FIX.items():
        say(f"  '{old}' -> '{new}': {int((df['category'] == old).sum())} rows")
    df["category"] = df["category"].replace(CATEGORY_FIX)

    df["category_group"] = df["category"].map(CATEGORY_GROUP).fillna("Other")
    unmapped = sorted(df.loc[df["category_group"] == "Other", "category"].unique())
    say(f"Categories without a group (shown as 'Other'): {unmapped if unmapped else 'none'}")
    say(f"Distinct categories after cleaning: {df['category'].nunique()}")

    # NumPy: label every row as Income, Expense or Transfer
    df["flow_type"] = np.select(
        [df["category"].eq(TRANSFER_CATEGORY),
         df["transaction_type"].eq("credit"),
         df["transaction_type"].eq("debit")],
        ["Transfer", "Income", "Expense"],
        default="Unknown",
    )
    # NumPy: signed amount (+ income, - expense, 0 for transfers)
    df["net_amount"] = np.select(
        [df["flow_type"].eq("Income"), df["flow_type"].eq("Expense")],
        [df["amount"], -df["amount"]],
        default=0.0,
    ).round(2)

    say("\nRows by flow type:")
    say(df["flow_type"].value_counts().to_string())

    # ---- 7. Save -----------------------------------------------------------
    df = df.sort_values(["date"], kind="stable").reset_index(drop=True)
    df.insert(0, "transaction_id", np.arange(1, len(df) + 1))
    columns = ["transaction_id", "date", "year", "month", "month_key", "month_start",
               "month_name", "day_of_week", "description", "category", "category_group",
               "account_name", "transaction_type", "flow_type", "amount", "net_amount"]
    df = df[columns]

    CLEAN_FILE.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(CLEAN_FILE, index=False, date_format="%Y-%m-%d")

    say("\n[5] RESULT")
    say(f"Rows in : {raw_rows}")
    say(f"Rows out: {len(df)}")
    say(f"Clean file saved to: {CLEAN_FILE}")

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    REPORT_FILE.write_text("\n".join(report), encoding="utf-8")


if __name__ == "__main__":
    main()
