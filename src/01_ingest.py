"""01_ingest.py - verify the raw dataset and record its fingerprint.

Reads data/raw/data_jobs.csv (read-only). Writes results/00_manifest.json.
Does not clean, filter or modify the dataset.

Usage:
    uv run python src/01_ingest.py
    uv run python src/01_ingest.py --original ~/Downloads/data_jobs.csv
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_PATH = PROJECT_ROOT / "data" / "raw" / "data_jobs.csv"
RESULTS_DIR = PROJECT_ROOT / "results"
MANIFEST_PATH = RESULTS_DIR / "00_manifest.json"

SOURCE_URL = "https://huggingface.co/datasets/lukebarousse/data_jobs"
SOURCE_NAME = "Luke Barousse - Data Jobs Dataset (2023)"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def count_rows_and_columns(path: Path) -> tuple[int, int]:
    """Count data rows and header columns without loading the file into memory."""
    with path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.reader(handle)
        header = next(reader)
        n_rows = sum(1 for _ in reader)
    return n_rows, len(header)


def main() -> None:
    parser = argparse.ArgumentParser(description="Verify the raw dataset.")
    parser.add_argument(
        "--original",
        type=Path,
        default=Path.home() / "Downloads" / "data_jobs.csv",
        help="Optional path to the original download, used to verify the copy.",
    )
    args = parser.parse_args()

    if not RAW_PATH.exists():
        raise SystemExit(f"Raw dataset not found: {RAW_PATH}")

    n_rows, n_cols = count_rows_and_columns(RAW_PATH)
    raw_hash = sha256(RAW_PATH)

    copy_matches_original = None
    original_hash = None
    if args.original.exists():
        original_hash = sha256(args.original)
        copy_matches_original = original_hash == raw_hash

    manifest = {
        "source_name": SOURCE_NAME,
        "source_url": SOURCE_URL,
        "raw_path": str(RAW_PATH.relative_to(PROJECT_ROOT)),
        "raw_bytes": RAW_PATH.stat().st_size,
        "raw_sha256": raw_hash,
        "n_data_rows": n_rows,
        "n_columns": n_cols,
        "original_path_checked": str(args.original) if args.original.exists() else None,
        "original_sha256": original_hash,
        "copy_matches_original": copy_matches_original,
        "verified_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    MANIFEST_PATH.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")

    print(f"rows (excluding header): {n_rows:,}")
    print(f"columns: {n_cols}")
    print(f"sha256: {raw_hash}")
    if copy_matches_original is None:
        print("original not found; copy not compared")
    elif copy_matches_original:
        print("copy matches original: yes")
    else:
        print("copy matches original: NO - investigate before continuing")
        raise SystemExit(1)
    print(f"wrote {MANIFEST_PATH.relative_to(PROJECT_ROOT)}")


if __name__ == "__main__":
    main()
