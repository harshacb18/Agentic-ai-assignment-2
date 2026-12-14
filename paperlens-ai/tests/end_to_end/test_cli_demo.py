"""The demonstration CLI runs the real workflow end to end in a fresh data directory."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def test_run_demo_scenario_e(tmp_path: Path):
    env = {
        **os.environ,
        "DATA_DIR": str(tmp_path / "data"),
        "CHROMA_DIR": str(tmp_path / "data" / "chroma"),
        "UPLOAD_DIR": str(tmp_path / "data" / "uploads"),
        "PAPERLENS_DB": str(tmp_path / "data" / "demo.db"),
        "EMBEDDING_BACKEND": "hashing",
        "LLM_PROVIDER": "mock",
    }
    result = subprocess.run(
        [sys.executable, "scripts/run_demo.py", "--scenario", "E"],
        cwd=str(PROJECT_ROOT),
        env=env,
        capture_output=True,
        text=True,
        timeout=600,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    summary_path = PROJECT_ROOT / "docs" / "demonstrations" / "generated" / "scenarios_summary.json"
    assert summary_path.exists()
    summary = json.loads(summary_path.read_text(encoding="utf-8"))
    assert "E" in summary
    assert summary["E"]["revision_count"] >= 1
    assert summary["E"]["routing"] == "APPROVE"
    assert summary["E"]["report_id"]
    report_path = PROJECT_ROOT / "docs" / "demonstrations" / "generated" / "scenario_E_report.md"
    assert report_path.exists()
    assert "EV-INVALID-9999" not in report_path.read_text(encoding="utf-8")


def test_download_script_manifest_is_valid():
    manifest = json.loads((PROJECT_ROOT / "data" / "sources.json").read_text(encoding="utf-8"))
    papers = manifest["papers"]
    assert len(papers) >= 3
    for paper in papers:
        assert paper["title"]
        assert paper["authors"]
        assert paper["year"]
        assert paper["pdf_url"].startswith("https://")
        assert paper["license"]
        assert paper["local_filename"].endswith(".pdf")
