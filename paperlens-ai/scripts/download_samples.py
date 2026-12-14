"""Download the genuine open-access sample papers listed in data/sources.json.

The repository does not bundle third-party PDFs. Run this script once to populate
``data/sample_papers`` locally, then use "Load sample documents" in the UI.

Usage:
    python scripts/download_samples.py            # download all missing papers
    python scripts/download_samples.py --check    # only verify the source URLs
    python scripts/download_samples.py --force    # re-download everything
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

import requests

PROJECT_ROOT = Path(__file__).resolve().parent.parent
SOURCES = PROJECT_ROOT / "data" / "sources.json"
TARGET = PROJECT_ROOT / "data" / "sample_papers"
TIMEOUT = 120


def load_manifest() -> list[dict]:
    data = json.loads(SOURCES.read_text(encoding="utf-8"))
    papers = data.get("papers", [])
    if not papers:
        raise SystemExit("data/sources.json contains no papers.")
    return papers


def check_sources(papers: list[dict]) -> int:
    failures = 0
    for paper in papers:
        url = paper["pdf_url"]
        try:
            response = requests.head(url, timeout=30, allow_redirects=True)
            ok = response.status_code < 400 and "pdf" in response.headers.get("content-type", "application/pdf")
            print(f"[{'OK ' if ok else 'FAIL'}] {paper['local_filename']} <- {url} (HTTP {response.status_code})")
            failures += 0 if ok else 1
        except requests.RequestException as exc:
            print(f"[FAIL] {paper['local_filename']} <- {url} ({exc})")
            failures += 1
    return failures


def download(papers: list[dict], force: bool = False) -> int:
    TARGET.mkdir(parents=True, exist_ok=True)
    failures = 0
    manifest_local: dict[str, dict] = {}
    for paper in papers:
        destination = TARGET / paper["local_filename"]
        if destination.exists() and not force:
            print(f"[SKIP] {destination.name} already present ({destination.stat().st_size // 1024} KB)")
        else:
            try:
                response = requests.get(paper["pdf_url"], timeout=TIMEOUT)
                response.raise_for_status()
                content = response.content
                if not content.startswith(b"%PDF") or len(content) < 20_000:
                    raise ValueError("response is not a valid PDF")
                destination.write_bytes(content)
                print(f"[OK  ] {destination.name} ({len(content) // 1024} KB)")
            except (requests.RequestException, ValueError) as exc:
                print(f"[FAIL] {destination.name}: {exc}")
                failures += 1
                continue
        digest = hashlib.sha256(destination.read_bytes()).hexdigest()
        manifest_local[paper["local_filename"]] = {
            "sha256": digest,
            "bytes": destination.stat().st_size,
            "source_url": paper["source_url"],
            "title": paper["title"],
            "downloaded_from": paper["pdf_url"],
        }
    (TARGET / "download_manifest.json").write_text(json.dumps(manifest_local, indent=2), encoding="utf-8")
    return failures


def main() -> int:
    parser = argparse.ArgumentParser(description="Fetch genuine open-access sample papers.")
    parser.add_argument("--check", action="store_true", help="verify source URLs only")
    parser.add_argument("--force", action="store_true", help="re-download existing files")
    args = parser.parse_args()
    papers = load_manifest()
    if args.check:
        failures = check_sources(papers)
    else:
        failures = download(papers, force=args.force)
    if failures:
        print(f"\n{failures} paper(s) could not be fetched. The synthetic fixtures still let you run every demo.")
        return 1
    print("\nAll sample papers available in data/sample_papers.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
