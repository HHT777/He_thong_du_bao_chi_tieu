"""Read-only curated research artifact access."""

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
RESULT_FILES = ("reproduction.json", "e4_robustness.json", "external_berka.json")


def lab_results() -> dict[str, object]:
    """Return only statuses and source paths from committed research JSONs."""
    entries = []
    for name in RESULT_FILES:
        path = ROOT / "artifacts/results" / name
        if path.is_file():
            payload = json.loads(path.read_text(encoding="utf-8"))
            entries.append(
                {
                    "file": name,
                    "status": payload.get("status"),
                    "data_source": payload.get("data_source"),
                }
            )
    return {
        "results": entries,
        "disclaimer": "Dữ liệu mô phỏng chỉ áp dụng cho các kịch bản đã tạo.",
    }


def lab_model() -> dict[str, object]:
    """Return selected model metadata without its large calibration residual arrays."""
    path = ROOT / "artifacts/models/active.json"
    payload = json.loads(path.read_text(encoding="utf-8"))
    return {
        "method": payload["method"],
        "marks": payload["marks"],
        "recommended_alert_policy": payload["recommended_alert_policy"],
        "theta3_recommended": payload["theta3_recommended"],
        "p_star3_recommended": payload["p_star3_recommended"],
        "known_limitations": payload.get("known_limitations") or [],
        "calibration_note": payload.get("calibration_note"),
        "disclaimer": payload.get("disclaimer"),
        "source": "artifacts/models/active.json",
    }
