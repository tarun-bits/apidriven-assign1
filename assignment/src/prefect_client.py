import json
import os
from pathlib import Path

import httpx
from dotenv import load_dotenv

from src.config import REPORT_DIR, ROOT

load_dotenv(ROOT / ".env")


def _api_settings() -> tuple[str, str]:
    api_url = os.getenv("PREFECT_API_URL", "").rstrip("/")
    api_key = os.getenv("PREFECT_API_KEY", "")
    if not api_url or not api_key:
        raise RuntimeError(
            "Set PREFECT_API_URL and PREFECT_API_KEY in assignment/.env "
            "(see .env.example). Or run: prefect cloud login"
        )
    return api_url, api_key


def _get(path: str) -> dict | list:
    api_url, api_key = _api_settings()
    headers = {"Authorization": f"Bearer {api_key}"}
    with httpx.Client(timeout=30.0) as client:
        response = client.get(f"{api_url}{path}", headers=headers)
        response.raise_for_status()
        return response.json()


def _post(path: str, payload: dict | None = None) -> dict | list:
    api_url, api_key = _api_settings()
    headers = {"Authorization": f"Bearer {api_key}"}
    with httpx.Client(timeout=30.0) as client:
        response = client.post(f"{api_url}{path}", headers=headers, json=payload or {})
        response.raise_for_status()
        return response.json()


def fetch_application_details() -> dict:
    """Retrieve at least four Prefect application details via built-in APIs."""
    flows = _post("/flows/filter", {"limit": 20})
    deployments = _post("/deployments/filter", {"limit": 20})
    flow_runs = _post("/flow_runs/filter", {"limit": 20, "sort": "START_TIME_DESC"})
    work_pools = _post("/work_pools/filter", {"limit": 20})

    details = {
        "flow_count": len(flows) if isinstance(flows, list) else 0,
        "deployment_count": len(deployments) if isinstance(deployments, list) else 0,
        "recent_flow_run_count": len(flow_runs) if isinstance(flow_runs, list) else 0,
        "work_pool_count": len(work_pools) if isinstance(work_pools, list) else 0,
        "flows": [
            {
                "id": item.get("id"),
                "name": item.get("name"),
                "created": item.get("created"),
            }
            for item in (flows if isinstance(flows, list) else [])[:5]
        ],
        "deployments": [
            {
                "id": item.get("id"),
                "name": item.get("name"),
                "flow_id": item.get("flow_id"),
                "paused": item.get("paused"),
                "schedule": item.get("schedule") or item.get("schedules"),
            }
            for item in (deployments if isinstance(deployments, list) else [])[:5]
        ],
        "recent_flow_runs": [
            {
                "id": item.get("id"),
                "name": item.get("name"),
                "state_type": (item.get("state") or {}).get("type"),
                "start_time": item.get("start_time"),
            }
            for item in (flow_runs if isinstance(flow_runs, list) else [])[:5]
        ],
        "work_pools": [
            {
                "id": item.get("id"),
                "name": item.get("name"),
                "type": item.get("type"),
            }
            for item in (work_pools if isinstance(work_pools, list) else [])[:5]
        ],
    }

    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    out = REPORT_DIR / "prefect_details.json"
    out.write_text(json.dumps(details, indent=2), encoding="utf-8")
    return details
