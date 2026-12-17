-- FinSight SQL queries (MySQL 8)
-- Table: transactions
-- flow_type is 'Income', 'Expense' or 'Transfer'. Transfers (credit card payments)
-- are left out of every query so money is never counted twice.

-- name: kpi_summary
-- Overall numbers for the whole period
WITH monthly AS (
    SELECT month_key,
           SUM(CASE WHEN flow_type = 'Income'  THEN amount ELSE 0 END) AS income,
           SUM(CASE WHEN flow_type = 'Expense' THEN amount ELSE 0 END) AS expenses
    FROM transactions
    GROUP BY month_key
)
SELECT ROUND(SUM(income), 2)                                        AS total_income,
       ROUND(SUM(expenses), 2)                                      AS total_expenses,
       ROUND(SUM(income) - SUM(expenses), 2)                        AS total_savings,
       ROUND(100.0 * (SUM(income) - SUM(expenses)) / SUM(income), 1) AS savings_rate_pct,
       ROUND(AVG(expenses), 2)                                      AS avg_monthly_expenses,
       COUNT(*)                                                     AS months_covered
FROM monthly;

-- name: monthly_summary
-- Monthly income, expenses and savings (+ running total and change vs last month)
WITH monthly AS (
    SELECT month_key,
           MIN(month_start) AS month_start,
           ROUND(SUM(CASE WHEN flow_type = 'Income'  THEN amount ELSE 0 END), 2) AS income,
           ROUND(SUM(CASE WHEN flow_type = 'Expense' THEN amount ELSE 0 END), 2) AS expenses
    FROM transactions
    GROUP BY month_key
)
SELECT month_key,
       month_start,
       income,
       expenses,
       ROUND(income - expenses, 2)                                  AS savings,
       ROUND(100.0 * (income - expenses) / NULLIF(income, 0), 1)    AS savings_rate_pct,
       ROUND(SUM(income - expenses) OVER (ORDER BY month_key), 2)  AS cumulative_savings,
       ROUND(expenses - LAG(expenses) OVER (ORDER BY month_key), 2) AS expense_change_vs_prev_month
FROM monthly
ORDER BY month_key;

-- name: category_spending
-- Category-wise spending with share of total expenses
SELECT category,
       category_group,
       COUNT(*)                         AS transactions,
       ROUND(SUM(amount), 2)            AS total_spent,
       ROUND(AVG(amount), 2)            AS avg_transaction,
       ROUND(100.0 * SUM(amount) /
             (SELECT SUM(amount) FROM transactions WHERE flow_type = 'Expense'), 1) AS pct_of_expenses
FROM transactions
WHERE flow_type = 'Expense'
GROUP BY category, category_group
ORDER BY total_spent DESC;

-- name: category_group_spending
-- Spending by the broader category groups (the "major expense categories")
SELECT category_group,
       COUNT(*)              AS transactions,
       ROUND(SUM(amount), 2) AS total_spent,
       ROUND(100.0 * SUM(amount) /
             (SELECT SUM(amount) FROM transactions WHERE flow_type = 'Expense'), 1) AS pct_of_expenses
FROM transactions
WHERE flow_type = 'Expense'
GROUP BY category_group
ORDER BY total_spent DESC;

-- name: monthly_category_group
-- Spending per month per category group
SELECT month_key,
       category_group,
       ROUND(SUM(amount), 2) AS total_spent
FROM transactions
WHERE flow_type = 'Expense'
GROUP BY month_key, category_group
ORDER BY month_key, total_spent DESC;

-- name: top3_categories_each_month
-- The 3 biggest spending categories in every month
WITH ranked AS (
    SELECT month_key,
           category,
           SUM(amount) AS total_spent,
           RANK() OVER (PARTITION BY month_key ORDER BY SUM(amount) DESC) AS rnk
    FROM transactions
    WHERE flow_type = 'Expense'
    GROUP BY month_key, category
)
SELECT month_key, rnk AS rank_in_month, category, ROUND(total_spent, 2) AS total_spent
FROM ranked
WHERE rnk <= 3
ORDER BY month_key, rnk;

-- name: spending_by_account
-- Which account / card is used for spending
SELECT account_name,
       COUNT(*)              AS transactions,
       ROUND(SUM(amount), 2) AS total_spent
FROM transactions
WHERE flow_type = 'Expense'
GROUP BY account_name
ORDER BY total_spent DESC;

-- name: top_merchants
-- Top 10 places where money was spent
SELECT description AS merchant,
       COUNT(*)              AS transactions,
       ROUND(SUM(amount), 2) AS total_spent
FROM transactions
WHERE flow_type = 'Expense'
GROUP BY description
ORDER BY total_spent DESC
LIMIT 10;

-- name: largest_expenses
-- The 10 biggest single expenses
SELECT date, description, category, account_name, amount
FROM transactions
WHERE flow_type = 'Expense'
ORDER BY amount DESC, date
LIMIT 10;
