"""Run the whole FinSight pipeline: clean -> MySQL -> queries -> Power BI files -> tests."""
import os
import subprocess
import sys
from getpass import getpass
from pathlib import Path

SRC = Path(__file__).resolve().parent / "src"
STEPS = ["01_clean_data.py", "02_load_to_mysql.py", "03_run_queries.py",
         "04_export_for_powerbi.py", "05_verify.py"]

if os.getenv("MYSQL_PASSWORD") is None:  # ask once, pass to every step
    os.environ["MYSQL_PASSWORD"] = getpass("MySQL password (user 'root' unless you changed config.py): ")

for step in STEPS:
    print(f"\n{'#' * 60}\n# Running {step}\n{'#' * 60}")
    result = subprocess.run([sys.executable, str(SRC / step)])
    if result.returncode != 0:
        print(f"\nStopped: {step} failed.")
        sys.exit(result.returncode)

print("\nPipeline finished. Next: open Power BI and follow powerbi/POWERBI_GUIDE.md")
