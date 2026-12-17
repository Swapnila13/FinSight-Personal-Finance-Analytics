-- FinSight table definition (MySQL 8)
-- Run automatically by src/02_load_to_mysql.py. Safe to re-run.

DROP TABLE IF EXISTS transactions;

CREATE TABLE transactions (
    transaction_id   INT           NOT NULL PRIMARY KEY,
    date             DATE          NOT NULL,
    year             SMALLINT      NOT NULL,
    month            TINYINT       NOT NULL,
    month_key        CHAR(7)       NOT NULL,   -- e.g. 2018-01
    month_start      DATE          NOT NULL,   -- first day of the month
    month_name       VARCHAR(10)   NOT NULL,
    day_of_week      VARCHAR(10)   NOT NULL,
    description      VARCHAR(100)  NOT NULL,
    category         VARCHAR(50)   NOT NULL,
    category_group   VARCHAR(30)   NOT NULL,
    account_name     VARCHAR(30)   NOT NULL,
    transaction_type VARCHAR(10)   NOT NULL,   -- debit / credit (from the bank)
    flow_type        VARCHAR(10)   NOT NULL,   -- Income / Expense / Transfer
    amount           DECIMAL(10,2) NOT NULL,
    net_amount       DECIMAL(10,2) NOT NULL,
    INDEX idx_month (month_key),
    INDEX idx_category (category),
    INDEX idx_flow (flow_type)
);
