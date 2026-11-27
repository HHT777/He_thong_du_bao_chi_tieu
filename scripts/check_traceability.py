"""Generate and verify BR/UC links from Python docstrings and test names."""

import argparse
import ast
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
BR_CODES = tuple(f"BR{index:02}" for index in range(1, 20))
UC_CODES = tuple(f"UC{index:02}" for index in range(1, 11))
UC_TARGETS = {
    "UC01": ("/api/periods, /api/periods/{period_id}/limits", "Hạn mức", "test_br01_"),
    "UC02": ("/api/periods/{period_id}/transactions", "Giao dịch", "test_br05_"),
    "UC03": ("/api/transactions/{transaction_id}", "Giao dịch", "test_br07_"),
    "UC04": ("/api/categories", "Nhóm chi", "test_br02_"),
    "UC05": ("/api/periods/{period_id}/overview", "Tổng quan", "test_br06_"),
    "UC06": ("/api/periods/{period_id}/forecasts", "Tổng quan", "test_br09_"),
    "UC07": ("/api/alerts", "Cảnh báo", "test_br14_"),
    "UC08": ("/api/periods/{period_id}/review", "Rà soát", "test_br16_"),
    "UC09": ("/api/periods/{period_id}/close", "Đóng kỳ", "test_br17_"),
    "UC10": ("/api/periods/{period_id}/audit", "Truy vết", "test_br03_"),
}


def definitions(root: Path) -> dict[str, list[str]]:
    """Find BR references in actual function docstrings, not arbitrary comments."""
    found: dict[str, list[str]] = {code: [] for code in BR_CODES}
    for directory in ("app", "src/ngansach"):
        for path in sorted((root / directory).rglob("*.py")):
            tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
            for node in ast.walk(tree):
                if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    continue
                docstring = ast.get_docstring(node) or ""
                for code in BR_CODES:
                    if re.search(rf"\b{code}\b", docstring):
                        found[code].append(f"{path.relative_to(root).as_posix()}:{node.lineno}")
    return found


def tests(root: Path) -> dict[str, list[str]]:
    """Find BR-specific pytest functions, including browser tests."""
    found: dict[str, list[str]] = {code: [] for code in BR_CODES}
    for path in sorted((root / "tests").rglob("test_*.py")):
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                for code in BR_CODES:
                    if node.name.lower().startswith(f"test_{code.lower()}_"):
                        found[code].append(f"{path.relative_to(root).as_posix()}:{node.name}")
    return found


def render(root: Path) -> str:
    """Reject orphan BR/UC codes and render a deterministic trace table."""
    br_source = (root / "docs/rules/BR.md").read_text(encoding="utf-8")
    uc_source = (root / "docs/rules/UC.md").read_text(encoding="utf-8")
    assert tuple(re.findall(r"^\| (BR\d{2}) \|", br_source, re.M)) == BR_CODES
    assert tuple(re.findall(r"^\| (UC\d{2}) \|", uc_source, re.M)) == UC_CODES
    code, test = definitions(root), tests(root)
    lines = [
        "# Truy vết BR và UC",
        "",
        "Sinh bằng `python scripts/check_traceability.py --write`; kiểm bằng lệnh không tham số.",
        "",
        "| BR | Docstring mã | Test |",
        "| --- | --- | --- |",
    ]
    for br in BR_CODES:
        assert code[br], f"{br}: thiếu docstring mã"
        assert test[br], f"{br}: thiếu test có tên test_{br.lower()}_..."
        lines.append(f"| {br} | {', '.join(code[br])} | {', '.join(test[br])} |")
    lines.extend(["", "| UC | Endpoint | Màn hình | Test |", "| --- | --- | --- | --- |"])
    for uc in UC_CODES:
        endpoint, view, test_prefix = UC_TARGETS[uc]
        matched = [item for entries in test.values() for item in entries if test_prefix in item]
        assert matched, f"{uc}: thiếu test {test_prefix}"
        lines.append(f"| {uc} | {endpoint} | {view} | {matched[0]} |")
    return "\n".join(lines) + "\n"


def main() -> int:
    """Write or compare the generated document."""
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    expected = render(ROOT)
    destination = ROOT / "docs/traceability.md"
    if args.write:
        destination.write_text(expected, encoding="utf-8", newline="\n")
    else:
        assert destination.read_text(encoding="utf-8") == expected, (
            "Chạy --write để cập nhật bảng truy vết"
        )
    print("Verified 19 BR, 10 UC, docstrings, tests, and generated traceability.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
