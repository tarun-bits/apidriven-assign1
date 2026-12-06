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
BUSINESS_PROBLEM = (
    "Question: is heart disease present, given age, chest pain, blood pressure, cholesterol, and related fields? "
    "Decision the scores support: who to look at more closely in a screening setting. "
    "Label: target 1 means heart disease, target 0 means no heart disease. "
    "Every prediction response sets educational_use_only to true."
)
ROLL_NUMBER = "2025aa05171"
EMAIL = "2025aa05171@wilp.bits-pilani.ac.in"

API_HOST = "127.0.0.1"
API_PORT = 8081
