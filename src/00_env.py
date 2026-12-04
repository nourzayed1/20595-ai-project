"""00_env.py - record the software environment used for this project.

Writes results/00_env.txt so documented version numbers are traceable.

Usage:
    uv run python src/00_env.py
"""

from __future__ import annotations

import platform
import subprocess
import sys
from datetime import datetime, timezone
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
OUT_PATH = PROJECT_ROOT / "results" / "00_env.txt"
PACKAGES = ["pandas", "numpy", "statsmodels", "matplotlib", "scipy"]


def main() -> None:
    try:
        uv_version = subprocess.run(
            ["uv", "--version"], capture_output=True, text=True, check=False
        ).stdout.strip()
    except FileNotFoundError:
        uv_version = "uv not found on PATH"

    lines = [
        "Environment record",
        f"recorded_at_utc: {datetime.now(timezone.utc).isoformat(timespec='seconds')}",
        f"python_version: {sys.version.split()[0]}",
        f"python_executable: {sys.executable}",
        f"platform: {platform.platform()}",
        f"machine: {platform.machine()}",
        f"uv_version: {uv_version}",
        "",
        "packages:",
    ]
    for package in PACKAGES:
        try:
            lines.append(f"  {package}: {version(package)}")
        except PackageNotFoundError:
            lines.append(f"  {package}: not installed")

    OUT_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    print(f"\nwrote {OUT_PATH.relative_to(PROJECT_ROOT)}")


if __name__ == "__main__":
    main()
