"""Streamlit startup and page rendering (AppTest, no browser required)."""

from __future__ import annotations

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

PROJECT_ROOT = Path(__file__).resolve().parents[2]
PAGES = [
    "app.py",
    "pages/0_Dashboard.py",
    "pages/1_Paper_Library.py",
    "pages/2_Research_Assistant.py",
    "pages/3_Compare_Papers.py",
    "pages/4_Agent_Activity.py",
    "pages/5_Verification_Center.py",
    "pages/6_Human_Review.py",
    "pages/7_Reports.py",
    "pages/8_Settings.py",
]


def _run(script: str) -> AppTest:
    app = AppTest.from_file(str(PROJECT_ROOT / script), default_timeout=120)
    app.run()
    assert not app.exception, f"{script} raised: {app.exception}"
    return app


@pytest.mark.parametrize("script", PAGES)
def test_page_renders_without_exception(script: str):
    _run(script)


def test_dashboard_shows_onboarding_when_library_empty():
    app = _run("app.py")
    text = " ".join(block.value for block in app.markdown)
    assert "Multi-agent" in text or "PaperLens" in text
