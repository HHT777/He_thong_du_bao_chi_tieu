"""Build the weekly work plan by grouping actual Git commits by ISO week."""

from __future__ import annotations

import subprocess
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    """Summarize recorded work themes by ISO week without asserting individual completion."""
    result = subprocess.run(
        ["git", "log", "--date=short", "--format=%ad%x09%s"],
        cwd=ROOT,
        text=True,
        capture_output=True,
        check=False,
    )
    if result.returncode:
        print(result.stderr)
        return result.returncode
    weeks: dict[str, Counter[str]] = defaultdict(Counter)
    for line in result.stdout.splitlines():
        when, _, subject = line.partition("\t")
        try:
            day = date.fromisoformat(when)
        except ValueError:
            continue
        iso = day.isocalendar()
        lowered = subject.lower()
        if any(word in lowered for word in ("test", "check", "e2e", "quality", "security")):
            theme = "Kiểm thử, chất lượng và an toàn"
        elif any(word in lowered for word in ("research", "experiment", "data", "result", "model")):
            theme = "Thực nghiệm, dữ liệu và đánh giá"
        elif any(word in lowered for word in ("docs", "report", "p7", "diagram", "slide")):
            theme = "Tài liệu, mô hình hóa và báo cáo"
        elif any(word in lowered for word in ("web", "frontend", "ui", "dashboard")):
            theme = "Giao diện và trải nghiệm"
        else:
            theme = "Nghiệp vụ, API và nền tảng"
        weeks[f"{iso.year}-W{iso.week:02d}"][theme] += 1
    output = [
        "# Kế hoạch chi tiết theo tuần",
        "",
        "Tổng hợp nhóm chủ đề từ lịch sử Git; số lượng bản ghi không đo mức hoàn thành hoặc đóng góp cá nhân.",
        "",
        "| Tuần (ISO, theo Git) | Nhóm công việc ghi nhận | Thành viên thực hiện | Mức độ hoàn thành | Nhận xét GVHD |",
        "|---|---|---|---|---|",
    ]
    for week in sorted(weeks):
        work = "; ".join(
            f"{theme} ({count} bản ghi)" for theme, count in sorted(weeks[week].items())
        )
        output.append(f"| {week} | {work} | TODO | TODO | TODO |")
    path = ROOT / "docs/report/sections/ke_hoach_tuan.md"
    path.write_text("\n".join(output) + "\n", encoding="utf-8")
    print(
        f"WEEKLY_PLAN weeks={len(weeks)} commit_rows={sum(sum(items.values()) for items in weeks.values())}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
