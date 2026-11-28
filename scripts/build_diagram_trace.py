"""Generate a row-level source trace for PlantUML use case, activity, and sequence diagrams."""

from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
DIAGRAMS = ROOT / "docs/report/diagrams"


def main() -> int:
    """Parse diagram elements and write one trace row per use case/action/message."""
    rows = [
        "# Truy vết sơ đồ",
        "",
        "Sinh tự động từ các dòng use case, hoạt động và thông điệp trong PlantUML.",
        "",
        "| Sơ đồ | Phần tử | Nguồn |",
        "|---|---|---|",
    ]
    for path in sorted(DIAGRAMS.glob("*.puml")):
        text = path.read_text(encoding="utf-8")
        sources = next(
            (line.split("NGUỒN:", 1)[1].strip() for line in text.splitlines() if "NGUỒN:" in line),
            "đề xuất (chưa hiện thực)",
        )
        for line in text.splitlines():
            stripped = line.strip()
            element = None
            if path.name.startswith("01_") and stripped.startswith("usecase "):
                element = stripped
            elif path.name.startswith(("02_", "03_", "04_")) and stripped.startswith(":"):
                element = stripped[1:].rstrip(";").strip()
            elif path.name.startswith(("05_", "06_", "07_", "08_")) and re.search(
                r"(?:->|-->)", stripped
            ):
                element = stripped
            elif path.name.startswith(("09_", "10_")) and (
                stripped.startswith("class ") or re.search(r"(?:--|\.\.|\*--|o--)", stripped)
            ):
                element = stripped
            elif path.name.startswith(("11_", "12_", "13_", "14_", "17_", "18_")) and (
                re.search(r"(?:--> |<--|<-->|→)", stripped)
                or stripped.startswith(
                    ("rectangle ", "database ", "node ", "artifact ", "component ")
                )
            ):
                element = stripped
            elif path.name.startswith(("15_", "16_")) and stripped.startswith(":"):
                element = stripped[1:].rstrip(";").strip()
            elif path.name.startswith("19_") and stripped.startswith("["):
                element = stripped
            if element:
                escaped = element.replace("|", "\\|")
                rows.append(f"| `{path.name}` | {escaped} | {sources} |")
    output = ROOT / "docs/report/diagram_trace.md"
    output.write_text("\n".join(rows) + "\n", encoding="utf-8")
    print(f"DIAGRAM_TRACE_ELEMENTS={len(rows) - 6}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
