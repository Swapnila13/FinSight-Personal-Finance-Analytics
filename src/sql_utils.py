"""Small helper: read named SQL queries from sql/queries.sql.

Each query in the file starts with a line like:  -- name: monthly_summary
"""
from config import SQL_FILE


def load_queries(path=SQL_FILE):
    queries, name, lines = {}, None, []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("-- name:"):
            if name:
                queries[name] = "\n".join(lines).strip()
            name, lines = line.split(":", 1)[1].strip(), []
        elif name:
            lines.append(line)
    if name:
        queries[name] = "\n".join(lines).strip()
    return queries
