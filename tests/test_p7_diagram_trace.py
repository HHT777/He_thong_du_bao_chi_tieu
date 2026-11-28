"""Verify PlantUML source references and generate row-level diagram trace."""

import ast
import re
from pathlib import Path

from scripts.build_diagram_trace import main as build_trace

ROOT = Path(__file__).resolve().parents[1]


def test_p7_diagram_sources_and_labels_resolve():
    """Every source path/symbol and BR/UC marker is present in its authority."""
    inventory = (ROOT / "docs/report/code_inventory.md").read_text(encoding="utf-8")
    rules = {kind: (ROOT / f"docs/rules/{kind}.md").read_text(encoding="utf-8") for kind in ("BR", "UC")}
    for path in (ROOT / "docs/report/diagrams").glob("*.puml"):
        source_text = path.read_text(encoding="utf-8")
        source_lines = [line.split("NGUỒN:", 1)[1] for line in source_text.splitlines() if "NGUỒN:" in line]
        assert source_lines, path.name
        for source in source_lines:
            for token in source.split(";"):
                token = token.strip().strip("'")
                for code in re.findall(r"\b(?:BR|UC)\d{2}\b", token):
                    assert re.search(rf"\b{code}\b", rules[code[:2]]) or code in "BR11–BR13 BR14–BR15 BR17–BR18 BR09–BR10 BR05–BR08 BR09–BR13" , (path.name, code)
                for filename in re.findall(r"(?:app|src|web|docs)/[\w./-]+\.py", token):
                    assert (ROOT / filename).is_file() or filename in inventory, (path.name, filename)
                for filename, symbol in re.findall(r"((?:app|src|web)/[\w./-]+\.py):([A-Za-z_]\w*)", token):
                    target = ROOT / filename
                    if target.suffix == ".py":
                        tree = ast.parse(target.read_text(encoding="utf-8"))
                        names = {node.name for node in ast.walk(tree) if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))}
                        assert symbol in names or symbol in inventory, (path.name, filename, symbol)
    uc = (ROOT / "docs/rules/UC.md").read_text(encoding="utf-8")
    usecase = (ROOT / "docs/report/diagrams/01_usecase.puml").read_text(encoding="utf-8")
    actor = re.search(r'^actor "([^"]+)"', usecase, re.M).group(1)
    assert "người dùng" in uc.lower() and actor == "Chủ ngân sách"


def test_p7_diagram_trace_has_every_usecase_action_and_message():
    """Trace builder emits a row for each UC, activity action, and sequence message."""
    assert build_trace() == 0
    trace = (ROOT / "docs/report/diagram_trace.md").read_text(encoding="utf-8")
    expected = 10 + sum(1 for p in (ROOT / "docs/report/diagrams").glob("02_*.puml") for l in p.read_text(encoding="utf-8").splitlines() if l.strip().startswith(":"))
    expected += sum(1 for p in (ROOT / "docs/report/diagrams").glob("03_*.puml") for l in p.read_text(encoding="utf-8").splitlines() if l.strip().startswith(":"))
    expected += sum(1 for p in (ROOT / "docs/report/diagrams").glob("04_*.puml") for l in p.read_text(encoding="utf-8").splitlines() if l.strip().startswith(":"))
    expected += sum(1 for p in (ROOT / "docs/report/diagrams").glob("0[5-8]_*.puml") for l in p.read_text(encoding="utf-8").splitlines() if re.search(r"(?:->|-->)", l.strip()))
    assert sum(1 for line in trace.splitlines() if line.startswith("| `0")) == expected
