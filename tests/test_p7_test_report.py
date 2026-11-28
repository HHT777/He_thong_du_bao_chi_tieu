"""Focused unit checks for the report builder's Chromium probe and failure handling."""

from pathlib import Path

from scripts import build_test_report


def test_p7_chromium_probe_uses_child_process_result(monkeypatch):
    """A successful launch means ready; failures retain the final stderr line."""
    calls = []

    def successful(command, **kwargs):
        calls.append((command, kwargs))
        return type("Result", (), {"returncode": 0, "stderr": "", "stdout": ""})()

    monkeypatch.setattr(build_test_report.subprocess, "run", successful)
    assert build_test_report.probe_chromium(Path("python.exe"))["ready"] is True
    assert "playwright.sync_api" in calls[0][0][-1]
    assert calls[0][1]["timeout"] == 60

    def failed(command, **kwargs):
        return type(
            "Result", (), {"returncode": 1, "stderr": "long traceback\nWinError 5", "stdout": ""}
        )()

    monkeypatch.setattr(build_test_report.subprocess, "run", failed)
    result = build_test_report.probe_chromium(Path("python.exe"))
    assert result == {"ready": False, "reason": "WinError 5"}


def test_p7_e2e_failure_still_writes_complete_report(tmp_path, monkeypatch):
    """Fail statuses do not prevent report rendering for remaining use cases."""
    monkeypatch.setattr(build_test_report, "ROOT", tmp_path)
    cases = [
        {
            "id": "UC01-TC01",
            "function": "limit",
            "description": "chính",
            "expected": "ok",
            "test_ref": "tests/test_x.py::test_bad",
        },
        {
            "id": "UC02-TC01",
            "function": "tx",
            "description": "phụ",
            "expected": "ok",
            "test_ref": "tests/test_y.py::test_unrun",
        },
    ]
    counts = build_test_report.build_report(
        cases,
        {"tests/test_x.py::test_bad": ("Fail", "assertion failed")},
        "đã chạy, có Fail",
    )
    report = (tmp_path / "docs/generated/test_report.md").read_text(encoding="utf-8")
    assert counts["Fail"] == 1
    assert counts["Chưa chạy"] == 1
    assert "UC02-TC01" in report
