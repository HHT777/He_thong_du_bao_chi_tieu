"""Generate the decisions index from numbered decision filenames and headings."""

from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
DECISIONS = ROOT / "docs" / "decisions"


def main() -> int:
    """Write the sorted decision index from Markdown source files."""
    rows = [
        "# Chỉ mục quyết định",
        "",
        "Danh sách sinh từ tên tệp và tiêu đề Markdown.",
        "",
        "| Số | Quyết định | Tệp |",
        "|---:|---|---|",
    ]
    for path in sorted(DECISIONS.glob("[0-9][0-9][0-9]-*.md")):
        match = re.match(r"(\d+)-", path.name)
        title = next(
            (
                line.lstrip("# ").strip()
                for line in path.read_text(encoding="utf-8").splitlines()
                if line.startswith("# ")
            ),
            path.stem,
        )
        rows.append(f"| {match.group(1)} | {title} | [`{path.name}`]({path.name}) |")
    (DECISIONS / "README.md").write_text("\n".join(rows) + "\n", encoding="utf-8")
    print(f"DECISION_INDEX count={len(rows) - 6}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
