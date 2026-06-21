#!/usr/bin/env python3
"""Fetch the Maven Analytics CRM Sales Opportunities dataset into src/data/.

The dataset is published by Maven Analytics for educational and portfolio use.
This script downloads the 5 CSVs (accounts, products, sales_teams,
sales_pipeline, metadata) and verifies row counts to catch silent failures
(wrong mirror, partial download, schema change).

Usage:
    python3 scripts/fetch_data.py
    python3 scripts/fetch_data.py --url <custom-base-url>

If automated download fails (Maven URL changed, firewall, offline), download
the dataset manually from Maven Analytics' data-playground and drop the 5 CSVs
into src/data/. See data/README.md for full instructions.
"""
from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path
from urllib.parse import urljoin

try:
    import requests
except ImportError:
    print("Missing dependency: requests. Run `pip install -r requirements.txt` first.", file=sys.stderr)
    sys.exit(1)


# Maven Analytics publishes the CRM Sales Opportunities dataset for portfolio
# use. The official source is mavenanalytics.io/data-playground; community
# mirrors on Kaggle and GitHub also exist. If the default mirror moves,
# override with --url or download manually (see data/README.md).
DEFAULT_BASE_URL = "https://raw.githubusercontent.com/spencerpao/Sales_Pipeline_Analysis/main/data/"

# Expected files + minimum row counts (catches silent partial downloads /
# wrong-dataset confusion). Row counts are the canonical Maven CRM Sales
# Opportunities sizes.
FILES = {
    "accounts.csv":        85,
    "products.csv":         7,
    "sales_teams.csv":     35,
    "sales_pipeline.csv": 8800,
    "metadata.csv":         0,  # optional, no min check
}

REPO_ROOT = Path(__file__).resolve().parent.parent
DEST_DIR = REPO_ROOT / "src" / "data"


def fetch_one(base_url: str, fname: str, dest: Path) -> int:
    url = urljoin(base_url.rstrip("/") + "/", fname)
    print(f"  → {url}")
    r = requests.get(url, timeout=30)
    if r.status_code == 404:
        return -1
    r.raise_for_status()
    dest.write_bytes(r.content)
    rows = max(0, r.text.count("\n") - 1)
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--url", default=DEFAULT_BASE_URL, help="Base URL serving the 5 CSVs")
    parser.add_argument("--force", action="store_true", help="Overwrite existing files")
    args = parser.parse_args()

    DEST_DIR.mkdir(parents=True, exist_ok=True)
    print(f"Fetching Maven CRM Sales Opportunities → {DEST_DIR}")
    print()

    failures = []
    for fname, min_rows in FILES.items():
        dest = DEST_DIR / fname
        if dest.exists() and not args.force:
            existing = max(0, dest.read_text().count("\n") - 1)
            print(f"✓ {fname:22s} already present ({existing:,} rows) — use --force to overwrite")
            continue
        try:
            rows = fetch_one(args.url, fname, dest)
            if rows < 0:
                if min_rows == 0:
                    print(f"⚠ {fname:22s} not at mirror (optional, skipping)")
                else:
                    failures.append((fname, "404 at mirror"))
                continue
            status = "✓" if rows >= min_rows else "⚠"
            note = "" if rows >= min_rows else f" (expected ≥{min_rows:,} — check mirror)"
            print(f"{status} {fname:22s} → {rows:,} rows{note}")
        except Exception as e:
            failures.append((fname, str(e)))
            print(f"✗ {fname:22s} failed — {e}")

    print()
    if failures:
        print("Some files failed. Either:")
        print("  - Try a different mirror with --url <BASE_URL>")
        print("  - Download manually from mavenanalytics.io/data-playground")
        print("    (search 'CRM Sales Opportunities') and drop CSVs into src/data/")
        sys.exit(1)
    print(f"Done. Data ready at {DEST_DIR}")


if __name__ == "__main__":
    main()
