# FinSight – Personal Finance Analytics

FinSight looks at one person's bank and credit card transactions and answers three simple questions:

1. How much money came in and went out each month?
2. How much money was saved?
3. Which kinds of spending take the most money?

**Tools used:** Python, Pandas, NumPy, MySQL, Power BI

![FinSight dashboard](powerbi/dashboard.png)

## What I found

- 806 transactions over 21 months (Jan 2018 – Sep 2019)
- Total income: 93,750
- Total expenses: 63,042.42
- Savings: 30,707.58, which is 32.8% of income
- Housing (mortgage/rent and home improvement) is about 70% of all spending
- Savings went below zero in May 2018 and June 2019 because of large one-off home-improvement payments

## How it works

1. **Clean the data** (Python, Pandas, NumPy): check for missing values and duplicates, fix dates, tidy category names, and mark every row as Income, Expense or Transfer.
2. **Store it in MySQL**: the clean data goes into a table called `transactions`.
3. **Ask questions with SQL**: monthly income, expenses and savings, and spending by category (see `sql/queries.sql`).
4. **Check the answers**: a test script compares the SQL results with a separate Pandas calculation.
5. **Show it in Power BI**: a dashboard with income vs expenses by month, the savings trend, and the biggest spending categories.

## Project folders

```
FinSight/
├── run_all.py            runs the whole pipeline
├── requirements.txt      Python libraries needed
├── data/raw/             the original Excel file
├── data/processed/       the cleaned CSV
├── src/                  Python scripts (clean, load, query, export, test)
├── sql/                  00_schema.sql (the table) and queries.sql (the analysis)
├── outputs/              cleaning report and SQL results
└── powerbi/              dashboard file, screenshot and CSVs for Power BI
```

## How to run it

1. Install Python 3.9+, MySQL Server 8+ and make sure MySQL is running.
2. Open the folder in a terminal and run:
   ```
   python -m venv .venv
   .venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   python run_all.py
   ```
3. Type your MySQL password when asked. It is never saved in any file.
4. The last line should say `All checks passed.`
5. Open `powerbi/FinSight.pbix` in Power BI Desktop to see the dashboard.

## Things to know

- The data was already clean: I found no missing values and no exact duplicate rows. The script still checks for them and prints the counts (see `outputs/cleaning_report.txt`).
- Credit card payments move money between accounts, so I marked them as **Transfer** and left them out of income and expenses. Otherwise the same money would be counted twice.
- This is a small data analysis project on one person's data. It is not a web app and has no machine learning.
- Dataset source: (https://www.kaggle.com/datasets/entrepreneurlife/personal-finance)
