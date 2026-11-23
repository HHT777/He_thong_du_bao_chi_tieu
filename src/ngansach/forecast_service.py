"""Read the selected P2 model and return an explainable checkpoint forecast."""

import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

from ngansach.features import FEATURES


ROOT = Path(__file__).resolve().parents[2]


def predict(
    features_dict: dict[str, int | float],
    mark_day: int,
    *,
    model_path: Path | None = None,
    metadata_path: Path | None = None,
) -> dict[str, object]:
    """BR06, BR12: forecast only from verified day-d features and explain LR terms."""
    meta_path = metadata_path or ROOT / "artifacts/models/active.json"
    model_file = model_path or ROOT / "artifacts/models/active.joblib"
    metadata = json.loads(meta_path.read_text(encoding="utf-8"))
    if mark_day not in metadata["marks"]:
        raise ValueError("Ngày dự báo không thuộc mốc đã cấu hình.")
    required = set(FEATURES) - {"mark_day"}
    allowed = required | {"limit", "last_transaction_day", "last_entry_day"}
    if set(features_dict) != allowed:
        raise ValueError("Thiếu đặc trưng hoặc có trường ngoài danh sách cho phép.")
    if any(
        features_dict[key] > mark_day or features_dict[key] < 0
        for key in ("last_transaction_day", "last_entry_day")
    ):
        raise ValueError("Đặc trưng chứa giao dịch hoặc ngày nhập sau mốc dự báo.")
    limit = features_dict["limit"]
    if isinstance(limit, bool) or not isinstance(limit, int) or limit <= 0:
        raise ValueError("Hạn mức phải là số nguyên đồng dương.")
    row = {
        name: mark_day if name == "mark_day" else float(features_dict[name]) for name in FEATURES
    }
    model = joblib.load(model_file)
    normalized = float(model.predict(pd.DataFrame([row], columns=list(FEATURES)))[0])
    point = normalized * limit
    residuals = np.asarray(metadata["residuals_vnd"][str(mark_day)], dtype=float)
    quantiles = metadata["quantiles_vnd"][str(mark_day)]
    if metadata.get("interval_method") == "normalized":
        calibrated = metadata["normalized_intervals"][str(mark_day)]
        scale = max(
            calibrated["scale_intercept_vnd"] + calibrated["scale_slope"] * point,
            calibrated["epsilon_vnd"],
        )
        radii = {level: calibrated["quantiles"][level] * scale for level in ("80", "90")}
    else:
        radii = quantiles
    contributions = {}
    if metadata["method"] == "lr":
        contributions = {
            name: int(round(float(coefficient) * row[name] * limit))
            for name, coefficient in zip(FEATURES, model.coef_)
        }
        contributions["intercept"] = int(round(float(model.intercept_) * limit))
    return {
        "point": max(0, int(round(point))),
        "lo80": max(0, int(round(point - radii["80"]))),
        "hi80": max(0, int(round(point + radii["80"]))),
        "lo90": max(0, int(round(point - radii["90"]))),
        "hi90": max(0, int(round(point + radii["90"]))),
        "p_exceed": float(np.mean(point + residuals > limit)),
        "method": metadata["method"],
        "confidence": "limited",
        "contributions": contributions,
    }
