import os
from pathlib import Path

# Get the parent directory of main.py (workspace root)
WORKSPACE_ROOT = Path(__file__).parent.parent.absolute()


CUSTOMERS_DATA = WORKSPACE_ROOT / "data" / "salon" / "customers"

ALL_CUSTOMERS_DATA = WORKSPACE_ROOT / "data" / "salon" / "all_customers"

