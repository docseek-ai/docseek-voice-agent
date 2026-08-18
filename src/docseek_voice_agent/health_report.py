"""Mock health-report fixture for the Docseek voice demo. No real PHI."""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Any

_FIXTURE = Path(__file__).parent / "fixtures" / "sample_health_report.json"

DISCLAIMER = (
    "This is a demo with sample data only. "
    "It is not a medical device and not a diagnosis."
)

HEALTH_REPORT_TOOL_INSTRUCTIONS = (
    "Demo health report: when a guest asks to pull up, see, or hear their health report, "
    "labs, vitals, or visit summary, you MUST call the get_health_report tool. "
    "Never invent labs, vitals, medications, or chart details. "
    "Always include the demo disclaimer from the tool result "
    "(demo data, not a medical device, not a diagnosis)."
)


@lru_cache(maxsize=1)
def load_mock_health_report() -> dict[str, Any]:
    """Load the single Alex Demo / MOCK-HR-0001 fixture."""
    with _FIXTURE.open(encoding="utf-8") as f:
        return json.load(f)


def spoken_summary() -> str:
    """Return a speakable mock report summary that always includes the disclaimer."""
    report = load_mock_health_report()
    patient = report["patient"]["display_name"]
    visit = report["visit"]
    vitals = report["vitals"]
    labs = ", ".join(f"{lab['name']} {lab['value']}" for lab in report["labs"])
    return (
        f"{DISCLAIMER} "
        f"I have a sample report for {patient} from {visit['date']} "
        f"with {visit['provider']} at {visit['clinic']}. "
        f"Reason: {visit['reason']}. "
        f"Vitals: blood pressure {vitals['blood_pressure']}, "
        f"heart rate {vitals['heart_rate']}, temperature {vitals['temperature']}. "
        f"Labs: {labs}. "
        f"{report['summary']}"
    )
