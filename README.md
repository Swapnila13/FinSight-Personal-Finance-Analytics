# FinSight - Personal Finance Analytics

Analyses one person's bank and credit-card transactions (Jan 2018 - Sep 2019) to answer:
**How much is earned and spent each month, how much is saved, and where does the money go?**

**Tools:** Python, Pandas, NumPy, SQL (MySQL), Power BI

## Pipeline

```
Raw Excel  ->  01 Clean (Pandas/NumPy)  ->  02 Load into MySQL  ->  03 SQL queries
                                                    |                     |
                                          05 Verify results      04 Export CSVs -> Power BI dashboard
```

## Project structure

```
FinSight/
|-- run_all.py                  # runs the whole pipeline with one command
|-- requirements.txt
|-- data/
|   |-- raw/personal_transactions_raw.xlsx
|   `-- processed/              # transactions_clean.csv (created by the scripts)
|-- src/
|   |-- config.py               # paths + category rules
|   |-- 01_clean_data.py        # Python / Pandas / NumPy cleaning
|   |-- 02_load_to_mysql.py     # creates the MySQL database + table and loads the data
|   |-- 03_run_queries.py       # runs sql/queries.sql, saves results
|   |-- 04_export_for_powerbi.py
|   `-- 05_verify.py            # checks SQL results against Pandas
|-- sql/
|   |-- 00_schema.sql           # CREATE TABLE for MySQL
|   `-- queries.sql             # all analysis queries, each with a comment
|-- outputs/                    # cleaning_report.txt + query_results/*.csv
`-- powerbi/
    |-- data/                   # CSVs for Power BI
    `-- POWERBI_GUIDE.md        # step-by-step dashboard instructions
```

## How to run it in VS Code

**One-time setup**
0. Install **MySQL Server 8.0+** and **MySQL Workbench** (https://dev.mysql.com/downloads/mysql/ - the MySQL Installer for Windows installs both). Remember the **root password** you choose; make sure the MySQL service is running.
1. Install **Python 3.9+** from python.org (tick *Add Python to PATH* on Windows) and **VS Code** with the **Python** extension.
2. In VS Code: **File -> Open Folder...** -> choose the `FinSight` folder.
3. Open the terminal: **Terminal -> New Terminal**.
4. Create and activate a virtual environment:
   - Windows (PowerShell): `python -m venv .venv` then `.venv\Scripts\Activate.ps1`
     (if PowerShell blocks it, run `Set-ExecutionPolicy -Scope Process Bypass` first, or use Command Prompt: `.venv\Scripts\activate.bat`)
   - Mac / Linux: `python3 -m venv .venv` then `source .venv/bin/activate`
5. Install the libraries: `pip install -r requirements.txt`
6. If VS Code asks, choose the `.venv` interpreter (or press `Ctrl+Shift+P` -> *Python: Select Interpreter*).

**Run everything**
```
python run_all.py
```
It asks for your MySQL password once (typing is hidden), creates the `finsight` database and `transactions` table, and ends with `All checks passed.`

To avoid typing the password each time: `$env:MYSQL_PASSWORD="yourpassword"` (PowerShell) or `set MYSQL_PASSWORD=yourpassword` (Command Prompt) before running. Never save the password inside a file you put on GitHub.
If your MySQL user is not `root` or the port is not 3306, edit the bottom of `src/config.py`.

**Look at the data in MySQL Workbench** (nice for interviews): connect, run `USE finsight;`, then `SELECT * FROM transactions LIMIT 20;`. You can open `sql/queries.sql` in Workbench and run any query there; the `-- name:` lines are just comments.

**Or run step by step** (good for learning): `python src/01_clean_data.py`, then `02`, `03`, `04`, `05`.

**Look at the results**
- `outputs/cleaning_report.txt` - what the cleaning found and fixed
- `outputs/query_results/*.csv` - the answer to every SQL query
- `sql/queries.sql` - open it and read the queries
- Then build the dashboard with `powerbi/POWERBI_GUIDE.md`

## What each resume bullet maps to

| Resume bullet | Where it lives |
|---|---|
| Cleaned and processed transaction records with Python and Pandas (missing values, duplicates, dates, categories) | `src/01_clean_data.py`, `outputs/cleaning_report.txt` |
| SQL queries for monthly expenses, savings and category-wise spending | `sql/queries.sql` (`monthly_summary`, `category_spending`, ...) |
| Power BI dashboard of spending patterns and major expense categories | `powerbi/` |

## Honest notes about the data (read before an interview)

- The dataset has **806 transactions**, 7 columns, 21 months.
- It was **already tidy**: the checks found **0 missing values**, **0 exact duplicates**, and the
  dates were already valid. The scripts still run all of these checks and print the counts.
- The cleaning that really changed the data: merging 2 duplicate-meaning categories
  (3 rows), standardising text, converting dates and building month columns, adding
  category groups, and **labelling credit-card payments as Transfers**.
- Same-day, same-amount "duplicates" (46 rows) are the two sides of card payments, not errors.
- Because it is clean data, do not claim you found and fixed hundreds of missing values.

## Explain it simply (interview cheat-sheet)

- **Why exclude credit-card payments?** Paying a card bill moves money between your own
  accounts. The real spending is already counted when you swipe the card. Counting the bill
  too would count the same money twice.
- **How is savings calculated?** Savings = income (paychecks) - expenses (debits that are not transfers).
- **Why SQL if Pandas can do it?** SQL is the standard way to query databases at work (needs MySQL 8 for window functions); the
  queries use `GROUP BY`, `CASE WHEN`, a CTE and window functions (`SUM() OVER`, `LAG`, `RANK`).
- **Why is May 2018 negative?** One large home-improvement payment (8,000) in that month.
- **How did you check the SQL was right?** `05_verify.py` recomputes the totals in Pandas
  and compares them with the SQL results.
- **Why a clean table schema?** `sql/00_schema.sql` defines proper types (DATE, DECIMAL for money) and indexes, instead of letting Pandas guess.
- **Any MySQL gotchas?** Yes: `year_month` and `rank` are reserved words in MySQL, so the columns are named `month_key` and `rank_in_month`.
