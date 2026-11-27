"""Validate the minimum provenance and completion contract for quick experiment JSON."""

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "artifacts/results"
FILES = (
    "reproduction.json",
    "e1_ablation.json",
    "e2_scenarios.json",
    "e3_probabilistic.json",
    "e1_multiseed.json",
    "e4_robustness.json",
)


def main() -> int:
    """Fail on missing, incomplete, or provenance-free results."""
    for name in FILES:
        data = json.loads((RESULTS / name).read_text(encoding="utf-8"))
        assert isinstance(data, dict), name
        assert isinstance(data.get("git_sha"), str) and data["git_sha"], name
        assert isinstance(data.get("library_versions"), dict) and data["library_versions"], name
        if name == "reproduction.json":
            assert data.get("status") == "PASS_WITH_ENV_DRIFT", name
        if name in {"e1_multiseed.json", "e4_robustness.json"}:
            assert data.get("status") == "COMPLETE", name
    print(f"Validated {len(FILES)} quick result JSON files and provenance fields.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
