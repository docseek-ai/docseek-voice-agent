"""Unit tests for the mock health-report fixture (no real PHI)."""

from docseek_voice_agent.health_report import (
    DISCLAIMER,
    load_mock_health_report,
    spoken_summary,
)


def test_load_mock_health_report_alex_demo() -> None:
    report = load_mock_health_report()
    assert report["report_id"] == "MOCK-HR-0001"
    assert report["patient"]["display_name"] == "Alex Demo"


def test_spoken_summary_includes_disclaimer() -> None:
    summary = spoken_summary()
    assert DISCLAIMER in summary
    assert "not a diagnosis" in summary.lower()
    assert "Alex Demo" in summary
    assert "demo" in summary.lower()
