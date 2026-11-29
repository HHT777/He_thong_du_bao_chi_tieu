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


def render_e4_summary(data: dict[str, Any]) -> str:
    """Summarize E4 at sigma 0.12 with means, standard deviations, and source pointers."""
    rows = [
        "# Tổng hợp E4 tại σ = 0,12",
        "",
        "Nguồn: `artifacts/results/e4_robustness.json`; trung bình ± độ lệch chuẩn qua seed, không phải khoảng tin cậy.",
        "",
        "| Kịch bản | WAPE ngày 20 — LR | WAPE ngày 20 — RF | WAPE ngày 20 — XGB | Chi phí k=3 — LR | Chi phí k=3 — RF | Chi phí k=3 — XGB |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for scenario in ("S0", "S1", "S2", "S3"):
        block = data["summary"][f"{scenario}|0.12"]
        wape = [
            f"{100 * block['wape'][model]['20']['mean']:.2f}% ± {100 * block['wape'][model]['20']['std']:.2f}%"
            for model in ("lr", "rf", "xgb")
        ]
        costs = [
            f"{block['cost3'][model]['mean']:.3f} ± {block['cost3'][model]['std']:.3f}"
            for model in ("lr", "rf", "xgb")
        ]
        rows.append(f"| {scenario} | " + " | ".join(wape + costs) + " |")
    rows.extend(
        [
            "",
            "Các số được đọc từ `summary` cho σ=0,12; không gộp độ lệch chuẩn giữa các mức σ. Chi phí là hàm tổn thất của thực nghiệm, không phải chi phí tiền tệ thực tế.",
        ]
    )
    return "\n".join(rows) + "\n"


def main() -> int:
    """Generate one markdown table per available JSON artifact and overview charts."""
    OUTPUT.mkdir(parents=True, exist_ok=True)
    numbers: dict[str, dict[str, Any]] = {}
    plot_rows: list[tuple[str, str, float]] = []
    e4_data: dict[str, Any] | None = None
    for filename in SOURCES:
        path = RESULTS / filename
        if not path.is_file():
            continue
        data = json.loads(path.read_text(encoding="utf-8"))
        if filename == "e4_robustness.json":
            e4_data = data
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

    if e4_data is not None:
        (OUTPUT / "research_summary.md").write_text(render_e4_summary(e4_data), encoding="utf-8")
    (OUTPUT / "NUMBERS.json").write_text(
        json.dumps(numbers, ensure_ascii=False, indent=2, allow_nan=False) + "\n",
        encoding="utf-8",
    )
    if e4_data is not None:
        import matplotlib

        matplotlib.use("Agg")
        import matplotlib.pyplot as plt

        scenarios = ("S0", "S1", "S2", "S3")
        figure, axis = plt.subplots(figsize=(9, 5))
        for model in ("lr", "rf", "xgb"):
            means = [
                e4_data["summary"][f"{scenario}|0.12"]["wape"][model]["20"]["mean"] * 100
                for scenario in scenarios
            ]
            axis.plot(scenarios, means, marker="o", label=model.upper())
        axis.set_title("WAPE ngày 20 theo kịch bản (σ = 0,12)")
        axis.set_ylabel("WAPE (%)")
        axis.set_xlabel("Kịch bản mô phỏng")
        axis.legend(title="Mô hình")
        axis.grid(axis="y", alpha=0.25)
        figure.tight_layout()
        figure.savefig(OUTPUT / "e4_wape_day20_sigma012.png", dpi=200)
        plt.close(figure)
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
