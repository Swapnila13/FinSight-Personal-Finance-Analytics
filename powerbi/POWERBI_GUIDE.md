# Building the FinSight Power BI dashboard

Power BI Desktop is a Windows app, so this part you build by hand (about 30-40 minutes).
All the data is already prepared in `powerbi/data/`.

## 1. Load the data
1. Open **Power BI Desktop** -> **Home -> Get data -> Text/CSV**.
2. Load these three files from `powerbi/data/` (click **Load** each time):
   - `transactions.csv`
   - `monthly_summary.csv`
   - `category_spending.csv`
3. Open **Model view** and check the data types:
   - `transactions[date]` and `transactions[month_start]` -> **Date**
   - `transactions[amount]` -> **Fixed decimal number**
4. No relationships are needed. Each table feeds its own visuals.

> **Optional - connect straight to MySQL instead of CSVs:** Get data -> MySQL database ->
> server `localhost`, database `finsight`, table `transactions`. Power BI may ask you to install the
> *MySQL Connector/NET* driver first. The CSV route above is simpler and gives the same results.

## 2. Create the measures
Select the `transactions` table -> **Home -> New measure**, and add one at a time:

```
Total Income = CALCULATE(SUM(transactions[amount]), transactions[flow_type] = "Income")

Total Expenses = CALCULATE(SUM(transactions[amount]), transactions[flow_type] = "Expense")

Net Savings = [Total Income] - [Total Expenses]

Savings Rate % = DIVIDE([Net Savings], [Total Income])

Avg Monthly Expenses = DIVIDE([Total Expenses], DISTINCTCOUNT(transactions[month_key]))
```
Format **Savings Rate %** as Percentage (Measure tools -> format -> %).

## 3. Build the visuals (one report page)
| # | Visual | Fields |
|---|--------|--------|
| 1 | **Card** x4 | Total Income, Total Expenses, Net Savings, Savings Rate % |
| 2 | **Clustered column chart** - income vs expenses by month | X-axis: `monthly_summary[month_start]` (use the date, not the hierarchy). Y-axis: `monthly_summary[income]`, `monthly_summary[expenses]` |
| 3 | **Line chart** - savings trend | X-axis: `monthly_summary[month_start]`. Y-axis: `monthly_summary[savings]` |
| 4 | **Donut chart** - major expense categories | Legend: `transactions[category_group]`. Values: `Total Expenses` |
| 5 | **Bar chart** - top categories | Y-axis: `category_spending[category]`. X-axis: `category_spending[total_spent]`. Sort descending, Top N = 10 |
| 6 | **Table** - top merchants (optional) | `transactions[description]`, `Total Expenses` (Top N = 10) |
| 7 | **Slicers** | `transactions[year]`, `transactions[account_name]` |

Tips:
- For visuals 4, 5 and 6, add the visual-level filter `flow_type = Expense`
  (or use the measure `Total Expenses`, which already filters expenses).
- Title the page **FinSight - Personal Finance Dashboard** and use one colour theme.
- Save as `powerbi/FinSight.pbix` and take a screenshot for your GitHub README.

## 4. Things the dashboard shows (verify these against your own visuals)
- Savings are positive in most months, but **May 2018** is negative because of a single
  large home-improvement payment.
- **Housing** is by far the largest expense group (mortgage plus home improvement).
- Credit card payments are **not** counted as spending (they are transfers), otherwise
  expenses would be double counted.
