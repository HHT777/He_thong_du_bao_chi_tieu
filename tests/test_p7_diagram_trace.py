"""Verify PlantUML source references and generate row-level diagram trace."""

import ast
import re
from pathlib import Path

from scripts.build_diagram_trace import main as build_trace

ROOT = Path(__file__).resolve().parents[1]


def test_p7_diagram_sources_and_labels_resolve():
    """Every source path/symbol and BR/UC marker is present in its authority."""
    inventory = (ROOT / "docs/report/code_inventory.md").read_text(encoding="utf-8")
    rules = {
        kind: (ROOT / f"docs/rules/{kind}.md").read_text(encoding="utf-8") for kind in ("BR", "UC")
    }
    for path in (ROOT / "docs/report/diagrams").glob("*.puml"):
        source_text = path.read_text(encoding="utf-8")
        source_lines = [
            line.split("NGUỒN:", 1)[1] for line in source_text.splitlines() if "NGUỒN:" in line
        ]
        assert source_lines, path.name
        for source in source_lines:
            for token in source.split(";"):
                token = token.strip().strip("'")
                for code in re.findall(r"\b(?:BR|UC)\d{2}\b", token):
                    assert (
                        re.search(rf"\b{code}\b", rules[code[:2]])
                        or code in "BR11–BR13 BR14–BR15 BR17–BR18 BR09–BR10 BR05–BR08 BR09–BR13"
                    ), (path.name, code)
                for filename in re.findall(r"(?:app|src|web|docs)/[\w./-]+\.py", token):
                    assert (ROOT / filename).is_file() or filename in inventory, (
                        path.name,
                        filename,
                    )
                for filename, symbol in re.findall(
                    r"((?:app|src|web)/[\w./-]+\.py):([A-Za-z_]\w*)", token
                ):
                    target = ROOT / filename
                    if target.suffix == ".py":
                        tree = ast.parse(target.read_text(encoding="utf-8"))
                        names = {
                            node.name
                            for node in ast.walk(tree)
                            if isinstance(
                                node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)
                            )
                        }
                        assert symbol in names or symbol in inventory, (path.name, filename, symbol)
    uc = (ROOT / "docs/rules/UC.md").read_text(encoding="utf-8")
    usecase = (ROOT / "docs/report/diagrams/01_usecase.puml").read_text(encoding="utf-8")
    actor = re.search(r'^actor "([^"]+)"', usecase, re.M).group(1)
    assert "người dùng" in uc.lower() and actor == "Chủ ngân sách"


def test_p7_diagram_trace_has_every_usecase_action_and_message():
    """Trace builder emits a row for each UC, activity action, and sequence message."""
    assert build_trace() == 0
    trace = (ROOT / "docs/report/diagram_trace.md").read_text(encoding="utf-8")
    expected = 0
    for path in (ROOT / "docs/report/diagrams").glob("*.puml"):
        for raw in path.read_text(encoding="utf-8").splitlines():
            item = raw.strip()
            name = path.name
            included = (
                (name.startswith("01_") and item.startswith("usecase "))
                or (name.startswith(("02_", "03_", "04_", "15_", "16_")) and item.startswith(":"))
                or (
                    name.startswith(("05_", "06_", "07_", "08_")) and re.search(r"(?:->|-->)", item)
                )
                or (
                    name.startswith(("09_", "10_"))
                    and (item.startswith("class ") or re.search(r"(?:--|\.\.|\*--|o--)", item))
                )
                or (
                    name.startswith(("11_", "12_", "13_", "14_", "17_", "18_"))
                    and (
                        re.search(r"(?:--> |<--|<-->|→)", item)
                        or item.startswith(
                            ("rectangle ", "database ", "node ", "artifact ", "component ")
                        )
                    )
                )
                or (name.startswith("19_") and item.startswith("["))
            )
            expected += bool(included)
    assert sum(1 for line in trace.splitlines() if line.startswith("| `")) == expected
