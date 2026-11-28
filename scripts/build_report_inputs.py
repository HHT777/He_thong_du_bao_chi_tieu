"""Build traceable report tables, figures, and NUMBERS.json from experiment artifacts."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from jinja2 import Template


ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "artifacts" / "results"
OUTPUT = ROOT / "docs" / "generated"
SOURCES = (
    "reproduction.json",
    "e1_ablation.json",
    "e1_multiseed.json",
    "e2_scenarios.json",
    "e3_probabilistic.json",
    "e4_robustness.json",
    "e6_normalized_conformal.json",
    "e7_outside_s0_coverage.json",
    "external_berka.json",
    "select_active.json",
)
TABLE = Template(
    "# {{ title }}\n\nNguồn: `{{ source }}` (JSON Pointer).\n\n"
    "| Chỉ số | Giá trị | JSON Pointer |\n|---|---:|---|\n"
    "{% for row in rows %}| `{{ row.key }}` | {{ row.value }} | `{{ row.pointer }}` |\n{% endfor %}"
)


def flatten(value: Any, pointer: str = "") -> list[dict[str, Any]]:
    """Flatten numeric and short text leaves with RFC 6901-style JSON pointers."""
    rows: list[dict[str, Any]] = []
    if isinstance(value, dict):
        for key, child in value.items():
            escaped = str(key).replace("~", "~0").replace("/", "~1")
            rows.extend(flatten(child, f"{pointer}/{escaped}"))
    elif isinstance(value, list):
        for index, child in enumerate(value):
            rows.extend(flatten(child, f"{pointer}/{index}"))
    elif isinstance(value, (int, float)) and not isinstance(value, bool):
        rows.append({"key": pointer.rsplit("/", 1)[-1], "value": value, "pointer": pointer})
    elif isinstance(value, str) and len(value) <= 100:
        rows.append({"key": pointer.rsplit("/", 1)[-1], "value": value, "pointer": pointer})
    return rows


def main() -> int:
    """Generate one markdown table per available JSON artifact and overview charts."""
    OUTPUT.mkdir(parents=True, exist_ok=True)
    numbers: dict[str, dict[str, Any]] = {}
    plot_rows: list[tuple[str, str, float]] = []
    for filename in SOURCES:
        path = RESULTS / filename
        if not path.is_file():
            continue
        data = json.loads(path.read_text(encoding="utf-8"))
        rows = flatten(data)
        source = f"artifacts/results/{filename}"
        stem = filename.removesuffix(".json")
        (OUTPUT / f"tables_{stem}.md").write_text(
            TABLE.render(title=f"Bảng đầu vào: {stem}", source=source, rows=rows),
            encoding="utf-8",
        )
        for row in rows:
            if isinstance(row["value"], (int, float)) and not isinstance(row["value"], bool):
                key = f"{stem}.{row['pointer'].lstrip('/').replace('/', '.')}"
                numbers[key] = {
                    "value": row["value"],
                    "source": source,
                    "json_pointer": row["pointer"],
                }
                if row["key"] in {"wape20", "cost3", "brier", "ece10"}:
                    plot_rows.append((stem, row["key"], float(row["value"])))

    (OUTPUT / "NUMBERS.json").write_text(
        json.dumps(numbers, ensure_ascii=False, indent=2, allow_nan=False) + "\n",
        encoding="utf-8",
    )
    if plot_rows:
        import matplotlib

        matplotlib.use("Agg")
        import matplotlib.pyplot as plt

        labels = [f"{source}:{metric}" for source, metric, _ in plot_rows]
        values = [value for _, _, value in plot_rows]
        height = max(4, min(18, len(labels) * 0.22))
        figure, axis = plt.subplots(figsize=(11, height))
        axis.barh(range(len(labels)), values)
        axis.set_yticks(range(len(labels)), labels, fontsize=7)
        axis.invert_yaxis()
        axis.set_xlabel("Giá trị lấy từ JSON nguồn")
        figure.tight_layout()
        figure.savefig(OUTPUT / "report_metrics.png", dpi=160)
        plt.close(figure)
    print(f"Generated {len(numbers)} traceable numbers from {len(SOURCES)} configured artifacts")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
