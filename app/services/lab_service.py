"""Read-only curated research artifact access."""

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
RESULT_FILES = ("reproduction.json", "e4_robustness.json", "external_berka.json")


def lab_results() -> dict[str, object]:
    """Return curated figures copied directly from committed research JSONs."""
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
    e4 = json.loads((ROOT / "artifacts/results/e4_robustness.json").read_text(encoding="utf-8"))
    berka = json.loads((ROOT / "artifacts/results/external_berka.json").read_text(encoding="utf-8"))
    scenarios = {}
    for scenario in ("S0", "S1", "S2", "S3"):
        row = e4["summary"][f"{scenario}|0.12"]
        scenarios[scenario] = {
            "wape": {
                model: {day: value["mean"] for day, value in marks.items()}
                for model, marks in row["wape"].items()
            },
            "cost3": {model: value["mean"] for model, value in row["cost3"].items()},
            "calibration": {
                day: {name: value["mean"] for name, value in metrics.items()}
                for day, metrics in row["probability_metrics"]["lr"].items()
            },
        }
    berka_t1 = berka["margins"]["0.05"]["T1"]
    return {
        "results": entries,
        "figures": {
            "scenarios": scenarios,
            "berka": {
                "wape": berka_t1["wape"],
                "cost3": {
                    model: values["cost"] for model, values in berka_t1["alerts"]["3"].items()
                },
                "margin": 0.05,
            },
        },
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
