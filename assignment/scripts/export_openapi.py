"""Export the FastAPI OpenAPI spec to ``assignment/openapi.json``.

Reads the live schema from the FastAPI app (same document served at
``/openapi.json``) and writes a static copy for submission and review.

Run from the assignment folder::

    python scripts/export_openapi.py
"""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from api.main import app

if __name__ == "__main__":
    spec = app.openapi()
    out = ROOT / "openapi.json"
    out.write_text(json.dumps(spec, indent=2), encoding="utf-8")
    print(f"Wrote {out}")
