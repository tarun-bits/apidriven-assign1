"""Stop the local Heart Disease API.

Finds the process listening on the API port from ``src/config.py`` and
stops it. Exits quietly when nothing is listening.

Run from the assignment folder::

    python scripts/shutdown_api.py
"""

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src.config import API_HOST, API_PORT


def listening_pids(port: int) -> set[int]:
    result = subprocess.run(
        ["netstat", "-ano", "-p", "TCP"],
        capture_output=True,
        text=True,
        check=False,
    )
    pids: set[int] = set()
    for line in result.stdout.splitlines():
        parts = line.split()
        if len(parts) < 5 or parts[0].upper() != "TCP":
            continue
        if parts[3].upper() != "LISTENING":
            continue
        _, _, port_text = parts[1].rpartition(":")
        if port_text != str(port):
            continue
        pids.add(int(parts[4]))
    return pids


def process_identity(pid: int) -> tuple[str, str]:
    command = (
        f"$p = Get-CimInstance Win32_Process -Filter 'ProcessId={pid}'; "
        "if ($null -eq $p) { '' } else { $p.Name + '|' + [string]$p.CommandLine }"
    )
    result = subprocess.run(
        ["powershell", "-NoProfile", "-Command", command],
        capture_output=True,
        text=True,
        check=False,
    )
    text = (result.stdout or "").strip()
    name, _, command_line = text.partition("|")
    return name.strip(), command_line.strip()


def is_api_process(name: str, command_line: str) -> bool:
    haystack = f"{name} {command_line}".lower()
    return "api.main" in haystack or "uvicorn" in haystack


def main() -> int:
    pids = listening_pids(API_PORT)
    if not pids:
        print(f"API is not running on {API_HOST}:{API_PORT}")
        return 0

    stopped = 0
    for pid in sorted(pids):
        name, command_line = process_identity(pid)
        if not is_api_process(name, command_line):
            detail = command_line or name or "unknown process"
            print(f"Port {API_PORT} is in use by PID {pid}, not this API: {detail}")
            return 1
        subprocess.run(["taskkill", "/PID", str(pid), "/T", "/F"], check=False)
        print(f"Stopped API process {pid} on {API_HOST}:{API_PORT}")
        stopped += 1

    return 0 if stopped else 1


if __name__ == "__main__":
    raise SystemExit(main())
