"""Enforce the P6 coverage gates from one pytest-cov data file."""

import json
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
GATES = (("app/domain/", 90), ("src/ngansach/", 85), ("", 80))


def main() -> int:
    """Report measured line coverage and fail if any locked threshold is missed."""
    report = ROOT / ".coverage.p6.json"
    result = subprocess.run(
        [sys.executable, "-m", "coverage", "json", "-o", str(report)],
        cwd=ROOT,
        check=False,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    if result.returncode:
        print(result.stderr or result.stdout, file=sys.stderr)
        return result.returncode
    files = json.loads(report.read_text(encoding="utf-8"))["files"]
    failed = False
    for prefix, minimum in GATES:
        selected = [
            row for path, row in files.items() if path.replace("\\", "/").startswith(prefix)
        ]
        if not selected:
            print(f"Không có file coverage cho {prefix or 'toàn bộ'}", file=sys.stderr)
            return 1
        covered = sum(row["summary"]["covered_lines"] for row in selected)
        statements = sum(row["summary"]["num_statements"] for row in selected)
        percent = 100 * covered / statements
        print(f"{prefix or 'total'}: {percent:.2f}% (yêu cầu ≥{minimum}%)")
        failed |= percent < minimum
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())
