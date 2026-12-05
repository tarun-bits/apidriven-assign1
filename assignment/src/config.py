from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
DATA_FILE = DATA_DIR / "heart.csv"
OUTPUT_DIR = ROOT / "outputs"
FIGURE_DIR = OUTPUT_DIR / "figures"
REPORT_DIR = OUTPUT_DIR / "reports"

TARGET_COL = "target"
NUMERIC_COLS = [
    "age",
    "trestbps",
    "chol",
    "thalach",
    "oldpeak",
]
CATEGORICAL_COLS = [
    "sex",
    "cp",
    "fbs",
    "restecg",
    "exang",
    "slope",
    "ca",
    "thal",
]
FEATURE_COLS = NUMERIC_COLS + CATEGORICAL_COLS

GROUP_ID = "103"
ROLL_NUMBER = "2025aa05171"
EMAIL = "2025aa05171@wilp.bits-pilani.ac.in"

API_HOST = "127.0.0.1"
API_PORT = 8081
