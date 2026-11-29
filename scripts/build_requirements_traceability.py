"""Build the report traceability matrix from BR, UC, test, and JUnit sources."""

from __future__ import annotations

import re
import xml.etree.ElementTree as ET
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]


def junit_status() -> dict[str, str]:
    """Map node IDs actually present in available JUnit files to their state."""
    result: dict[str, str] = {}
    for path in (ROOT / "docs/generated").glob("pytest_*.xml"):
        if path.name not in {"pytest_quick.xml", "pytest_e2e.xml", "pytest_slow.xml"}:
            continue
        root = ET.parse(path).getroot()
        for case in root.iter("testcase"):
            module = case.attrib.get("classname", "").replace(".", "/")
            node_id = f"{module}.py::{case.attrib.get('name', '')}"
            if case.find("failure") is not None or case.find("error") is not None:
                result[node_id] = "Fail"
            elif case.find("skipped") is not None:
                result[node_id] = "Chưa chạy"
            else:
                result[node_id] = "Pass"
    return result


def main() -> int:
    """Write a BR and UC matrix without inferring test results from references."""
    trace = (ROOT / "docs/traceability.md").read_text(encoding="utf-8")
    rules_br = (ROOT / "docs/rules/BR.md").read_text(encoding="utf-8")
    rules_uc = (ROOT / "docs/rules/UC.md").read_text(encoding="utf-8")
    cases = yaml.safe_load((ROOT / "docs/report/test_cases.yaml").read_text(encoding="utf-8"))[
        "cases"
    ]
    use_case_specs = (ROOT / "docs/report/sections/uc_specs.md").read_text(encoding="utf-8")
    statuses = junit_status()
    tests_by_uc: dict[str, list[str]] = {}
    for case in cases:
        tests_by_uc.setdefault(case["id"].split("-")[0], []).append(case.get("test_ref", ""))
    sources_by_uc: dict[str, str] = {}
    sections = re.split(r"(?=^### USE CASE \d{2}:)", use_case_specs, flags=re.M)
    for section in sections:
        code = re.search(r"^### USE CASE (\d{2}):", section, re.M)
        source_row = re.search(r"\| \*\*Nguồn\*\* \| ([^|]+) \|", section)
        if code and source_row:
            sources_by_uc[f"UC{code.group(1)}"] = source_row.group(1).replace("`", "").strip()

    rows = [
        "# Ma trận truy vết yêu cầu",
        "",
        "Sinh từ quy tắc, bảng use case, test case và JUnit hiện có. Trạng thái chỉ được đánh Pass/Fail khi node ID xuất hiện trong XML tương ứng.",
        "",
        "| Yêu cầu | Quy tắc | Use case | Thành phần hiện thực | Test tham chiếu | Kết quả JUnit |",
        "|---|---|---|---|---|---|",
    ]
    br_table = False
    for line in trace.splitlines():
        if line.startswith("| BR |"):
            br_table = True
            continue
        if br_table and not line.startswith("|"):
            break
        if br_table and line.startswith("|") and "---" not in line:
            cells = [cell.strip() for cell in line.strip("|").split("|")]
            if len(cells) != 4 or not re.fullmatch(r"BR\d{2}", cells[0]):
                continue
            rule = cells[0]
            rule_line = next(
                (item.strip() for item in rules_br.splitlines() if item.startswith(f"| {rule} |")),
                "",
            )
            content = rule_line.split("|", 3)[2].strip() if rule_line else ""
            tests = [item.strip() for item in cells[3].split(",") if item.strip()]
            outcome = ", ".join(
                f"{test}: {statuses.get(test, 'Chưa chạy/không có trong XML')}" for test in tests
            )
            rows.append(
                f"| {rule} — {content} | {rule} | — | {cells[2]} | {'; '.join(tests)} | {outcome or 'Chưa tự động hóa'} |"
            )

    for line in rules_uc.splitlines():
        match = re.match(r"\| (UC\d{2}) \| ([^|]+) \| ([^|]+) \|", line)
        if not match:
            continue
        use_case, title, rule = (value.strip() for value in match.groups())
        references = [item for item in tests_by_uc.get(use_case, []) if item]
        outcome = ", ".join(
            f"{item}: {statuses.get(item, 'Chưa chạy/không có trong XML')}" for item in references
        )
        rows.append(
            f"| {use_case} — {title} | {rule} | {use_case} | {sources_by_uc.get(use_case, 'Nguồn chưa chỉ rõ trong đặc tả')} | {'; '.join(references) or 'Chưa tự động hóa'} | {outcome or 'Chưa tự động hóa'} |"
        )

    target = ROOT / "docs/generated/requirements_traceability.md"
    target.write_text("\n".join(rows) + "\n", encoding="utf-8")
    print(f"RTM_CREATED rows={len(rows) - 7} junit_nodes={len(statuses)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
