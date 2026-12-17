"""MySQL connection helpers (pure Python - no compiled extras needed)."""
import os
from decimal import Decimal
from getpass import getpass

import mysql.connector
import pandas as pd

from config import MYSQL_DATABASE, MYSQL_HOST, MYSQL_PORT, MYSQL_USER


def _password():
    pw = os.getenv("MYSQL_PASSWORD")
    if pw is None:
        pw = getpass(f"MySQL password for user '{MYSQL_USER}': ")
        os.environ["MYSQL_PASSWORD"] = pw  # so later steps in this run don't ask again
    return pw


def get_connection(with_database=True):
    """Open a MySQL connection (optionally without selecting the finsight database)."""
    settings = dict(host=MYSQL_HOST, port=MYSQL_PORT, user=MYSQL_USER,
                    password=_password(), use_pure=True)
    if with_database:
        settings["database"] = MYSQL_DATABASE
    return mysql.connector.connect(**settings)


def read_df(conn, sql):
    """Run a SELECT and return the result as a Pandas DataFrame (MySQL decimals -> floats)."""
    cursor = conn.cursor()
    cursor.execute(sql)
    columns = [c[0] for c in cursor.description]
    rows = cursor.fetchall()
    cursor.close()
    df = pd.DataFrame(rows, columns=columns)
    for col in df.columns:
        if df[col].map(lambda v: isinstance(v, Decimal)).any():
            df[col] = pd.to_numeric(df[col].map(lambda v: None if v is None else float(v)))
    return df