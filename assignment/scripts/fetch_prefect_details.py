"""Print Prefect Cloud application details as JSON.

Calls the Prefect REST API for flows, deployments, recent flow runs, and
work pools. Needs ``PREFECT_API_URL`` and ``PREFECT_API_KEY`` in
``assignment/.env``. Also writes ``outputs/reports/prefect_details.json``.

Run from the assignment folder::

    python scripts/fetch_prefect_details.py
"""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from dotenv import load_dotenv

load_dotenv(ROOT / ".env")

from src.prefect_client import fetch_application_details

if __name__ == "__main__":
    details = fetch_application_details()
    print(json.dumps(details, indent=2))
