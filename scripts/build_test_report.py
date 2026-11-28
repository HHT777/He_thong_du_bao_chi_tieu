"""Run report test groups and derive case results only from JUnit XML."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
VENV_PYTHON = ROOT / ".venv" / "Scripts" / "python.exe"


def collected_ids() -> set[str]:
    """Collect actual pytest node IDs to reject stale case references."""
    result = subprocess.run(
        [str(VENV_PYTHON), "-m", "pytest", "--collect-only", "-q"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode:
        raise RuntimeError(result.stdout + result.stderr)
    return {
        line.strip()
        for line in result.stdout.splitlines()
        if line.strip().startswith("tests/") and "::" in line
    }


def xml_results(path: Path) -> dict[str, tuple[str, str]]:
    """Map pytest node IDs in JUnit XML to pass/fail and captured outcome."""
    if not path.exists():
        return {}
    root = ET.parse(path).getroot()
    results = {}
    for case in root.iter("testcase"):
        module = case.attrib.get("classname", "").replace(".", "/")
        nodeid = f"{module}.py::{case.attrib.get('name', '')}"
        failure = case.find("failure")
        error = case.find("error")
        skipped = case.find("skipped")
        if failure is not None or error is not None:
            element = failure if failure is not None else error
            results[nodeid] = (
                "Fail",
                (element.attrib.get("message") or element.text or "Fail").splitlines()[0],
            )
        elif skipped is not None:
            results[nodeid] = ("Chưa chạy", skipped.attrib.get("message", "skipped"))
        else:
            results[nodeid] = ("Pass", "Đạt theo JUnit XML")
    return results


def main() -> int:
    """Execute quick/e2e test suites and render traceable report statuses."""
    cases = yaml.safe_load((ROOT / "docs/report/test_cases.yaml").read_text(encoding="utf-8"))[
        "cases"
    ]
    available = collected_ids()
    stale = [
        case["test_ref"]
        for case in cases
        if case.get("test_ref") and case["test_ref"] not in available
    ]
    if stale:
        print("Invalid pytest node IDs:", *stale, sep="\n", file=sys.stderr)
        return 2
    result_dir = ROOT / "docs/generated"
    result_dir.mkdir(parents=True, exist_ok=True)
    quick_xml = result_dir / "pytest_quick.xml"
    e2e_xml = result_dir / "pytest_e2e.xml"
    quick = subprocess.run(
        [
            str(VENV_PYTHON),
            "-m",
            "pytest",
            "-m",
            "not slow and not e2e",
            "--junitxml",
            str(quick_xml),
        ],
        cwd=ROOT,
        check=False,
    )
    if quick.returncode:
        return quick.returncode
    chromium = Path(
        os.environ.get("PLAYWRIGHT_BROWSERS_PATH", str(Path.home() / "AppData/Local/ms-playwright"))
    )
    chromium_ready = chromium.exists() and any(chromium.glob("chromium-*/chrome-win/chrome.exe"))
    e2e_ran = False
    if chromium_ready:
        e2e = subprocess.run(
            [str(VENV_PYTHON), "-m", "pytest", "-m", "e2e", "--junitxml", str(e2e_xml)],
            cwd=ROOT,
            check=False,
        )
        if e2e.returncode:
            return e2e.returncode
        e2e_ran = True
    result_map = xml_results(quick_xml)
    if e2e_ran:
        result_map.update(xml_results(e2e_xml))
    summary = {key: 0 for key in ("Pass", "Fail", "Chưa tự động hóa", "Chưa chạy")}
    rows = [
        "# Kết quả kiểm thử theo use case",
        "",
        "Kết quả lấy từ JUnit XML; nhóm e2e: " + ("đã chạy" if e2e_ran else "chưa chạy e2e") + ".",
        "",
        "| Test case | Chức năng | Mô tả | Kết quả mong muốn | Kết quả thực tế | Trạng thái |",
        "|---|---|---|---|---|---|",
    ]
    for case in cases:
        ref = case.get("test_ref")
        if not ref:
            status, actual = "Chưa tự động hóa", "Không có test_ref"
        elif ref in result_map:
            status, actual = result_map[ref]
        elif ref.startswith("tests/e2e/") and not e2e_ran:
            status, actual = "Chưa chạy", "chưa chạy e2e"
        else:
            status, actual = "Chưa chạy", "Test không có trong XML lần chạy này"
        summary[status] += 1
        rows.append(
            f"| {case['id']} | {case['function']} | {case['description']} | {case['expected']} | {actual} | {status} |"
        )
    (result_dir / "test_report.md").write_text("\n".join(rows) + "\n", encoding="utf-8")
    (result_dir / "test_summary.json").write_text(
        json.dumps(
            {
                "counts": summary,
                "e2e_ran": e2e_ran,
                "source_xml": [str(quick_xml.relative_to(ROOT))]
                + ([str(e2e_xml.relative_to(ROOT))] if e2e_ran else []),
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    print(json.dumps(summary, ensure_ascii=False), "e2e_ran=", e2e_ran)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
