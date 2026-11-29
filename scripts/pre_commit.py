"""Guard staged files and run Ruff without external pre-commit hook dependencies."""

import argparse
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
MAX_BYTES = 5_000_000


def tracked_paths(all_files: bool) -> list[str]:
    """Return tracked or staged paths without splitting names at spaces."""
    command = (
        ["git", "ls-files", "-z"]
        if all_files
        else ["git", "diff", "--cached", "--name-only", "--diff-filter=ACMR", "-z"]
    )
    result = subprocess.run(command, cwd=ROOT, capture_output=True, check=True)
    return [item.decode("utf-8") for item in result.stdout.split(b"\0") if item]


def violations(paths: list[str]) -> list[str]:
    """Reject raw external data, databases, secrets, and large additions."""
    failures = []
    for name in paths:
        path = ROOT / name
        if name.startswith("data/external/") and name != "data/external/.gitkeep":
            failures.append(f"Dữ liệu ngoài không được commit: {name}")
        if path.name == ".env" or path.suffix.lower() in {".db", ".sqlite", ".sqlite3"}:
            failures.append(f"DB hoặc secret không được commit: {name}")
        staged = subprocess.run(
            ["git", "cat-file", "-s", f":{name}"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
        size = (
            int(staged.stdout)
            if staged.returncode == 0
            else (path.stat().st_size if path.is_file() else 0)
        )
        if size > MAX_BYTES:
            failures.append(f"File vượt {MAX_BYTES} byte: {name}")
    return failures


def main() -> int:
    """Run file gates and Ruff for staged Python files or the full tracked tree."""
    parser = argparse.ArgumentParser()
    parser.add_argument("--all", action="store_true")
    args = parser.parse_args()
    paths = tracked_paths(args.all)
    failures = violations(paths)
    if failures:
        print("\n".join(failures), file=sys.stderr)
        return 1
    python_files = [
        name
        for name in paths
        if name.endswith(".py")
        and name.split("/", 1)[0] in {"app", "src", "experiments", "scripts", "tests"}
        and (ROOT / name).is_file()
    ]
    for command in ("check", "format"):
        if not python_files:
            break
        args = [sys.executable, "-m", "ruff", command]
        if command == "format":
            args.append("--check")
        result = subprocess.run([*args, *python_files], cwd=ROOT, check=False)
        if result.returncode:
            return result.returncode
    print(f"Pre-commit: {len(paths)} file đã kiểm tra.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
