"""Run the heart-disease data pipeline once, locally.

Ingests the dataset, preprocesses it, runs EDA, and writes
``outputs/reports/pipeline_report.json`` plus the EDA figures under
``outputs/figures/``. This does not start the every-2-minutes Prefect Cloud
schedule; use ``python flows/heart_pipeline.py`` for that.

Run from the assignment folder::

    python scripts/run_pipeline_once.py
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from flows.heart_pipeline import heart_disease_pipeline

if __name__ == "__main__":
    result = heart_disease_pipeline()
    print(result)
