"""Build the weekly work plan by grouping actual Git commits by ISO week."""

from __future__ import annotations

import subprocess
from collections import defaultdict
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    """Write one row per ISO week with commit subjects and unfilled human fields."""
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
    weeks: dict[str, list[str]] = defaultdict(list)
    for line in result.stdout.splitlines():
        when, _, subject = line.partition("\t")
        try:
            day = date.fromisoformat(when)
        except ValueError:
            continue
        iso = day.isocalendar()
        weeks[f"{iso.year}-W{iso.week:02d}"].append(subject)
    output = [
        "# Kế hoạch chi tiết theo tuần",
        "",
        "Sinh từ ngày và chủ đề commit trong Git; một tuần không đồng nghĩa với mức hoàn thành cá nhân.",
        "",
        "| Tuần (ISO, theo Git) | Công việc ghi trong commit | Thành viên thực hiện | Mức độ hoàn thành | Nhận xét GVHD |",
        "|---|---|---|---|---|",
    ]
    for week in sorted(weeks):
        work = "; ".join(weeks[week]).replace("|", "\\|")
        output.append(f"| {week} | {work} | TODO | TODO | TODO |")
    path = ROOT / "docs/report/sections/ke_hoach_tuan.md"
    path.write_text("\n".join(output) + "\n", encoding="utf-8")
    print(f"WEEKLY_PLAN weeks={len(weeks)} commit_rows={sum(map(len, weeks.values()))}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
