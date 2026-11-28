"""Validate report metric aliases and flag untraceable numeric literals."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import yaml


ROOT = Path(__file__).resolve().parents[1]
SECTIONS = ROOT / "docs" / "report" / "sections"
ALIAS_FILE = ROOT / "docs" / "report" / "number_aliases.yaml"
NUMBERS_FILE = ROOT / "docs" / "generated" / "NUMBERS.json"
ALLOWLIST_FILE = ROOT / "docs" / "report" / "numeric_allowlist.yaml"
CHAPTERS = [
    SECTIONS / "mo_dau.md",
    *(SECTIONS / f"chuong_{i}.md" for i in range(1, 6)),
    SECTIONS / "ket_luan.md",
]
NUMBER = re.compile(r"(?<![A-Za-z_])\d+(?:[.,]\d+)?%?(?![A-Za-z_])")
PLACEHOLDER = re.compile(r"\{\{\s*n\(['\"]([^'\"]+)['\"]\)\s*\}\}")


def nested_get(value: object, dotted: str) -> object:
    """Resolve a dotted key in nested JSON objects."""
    current = value
    for part in dotted.split("."):
        if not isinstance(current, dict) or part not in current:
            raise KeyError(dotted)
        current = current[part]
    return current


def main() -> int:
    """Check aliases, placeholders, numeric drift, and project metadata TODOs."""
    aliases = yaml.safe_load(ALIAS_FILE.read_text(encoding="utf-8")) or {}
    numbers = json.loads(NUMBERS_FILE.read_text(encoding="utf-8"))
    allowlist = yaml.safe_load(ALLOWLIST_FILE.read_text(encoding="utf-8")) or {}
    invalid: list[str] = []
    for alias, target in aliases.items():
        if target not in numbers:
            invalid.append(f"alias không tồn tại: {alias} -> {target}")
    if invalid:
        print("\n".join(invalid), file=sys.stderr)
        return 1

    patterns = [
        (re.compile(item["pattern"]), item["reason"]) for item in allowlist.get("allowed", [])
    ]
    drift: list[str] = []
    used_aliases: set[str] = set()
    for path in CHAPTERS:
        text = path.read_text(encoding="utf-8")
        used_aliases.update(PLACEHOLDER.findall(text))
        for line_number, line in enumerate(text.splitlines(), 1):
            if line.lstrip().startswith("<!--"):
                continue
            if PLACEHOLDER.search(line):
                continue
            for match in NUMBER.finditer(line):
                token = match.group()
                if any(pattern.search(line) for pattern, _ in patterns):
                    continue
                drift.append(f"{path.relative_to(ROOT)}:{line_number}: {token} — {line.strip()}")
    unknown = sorted(used_aliases - aliases.keys())
    if unknown:
        print(f"Placeholder dùng alias chưa khai báo: {', '.join(unknown)}", file=sys.stderr)
        return 1

    catboost_hits = []
    for path in CHAPTERS:
        if re.search(r"catboost", path.read_text(encoding="utf-8"), re.IGNORECASE):
            catboost_hits.append(str(path.relative_to(ROOT)))

    meta = yaml.safe_load(
        (ROOT / "docs" / "report" / "project_meta.yaml").read_text(encoding="utf-8")
    )

    def find_todo(value: object, path: str = "") -> list[str]:
        if isinstance(value, dict):
            return [
                item
                for key, child in value.items()
                for item in find_todo(child, f"{path}.{key}".strip("."))
            ]
        if isinstance(value, list):
            return [
                item
                for index, child in enumerate(value)
                for item in find_todo(child, f"{path}[{index}]")
            ]
        return [path] if value == "TODO" else []

    todo = find_todo(meta)
    print(
        f"NUMBER_CHECK aliases={len(aliases)} valid={len(aliases)} placeholders={len(used_aliases)}"
    )
    print(f"PLACEHOLDER_TODO count={len(todo)} fields={', '.join(todo)}")
    print(f"NUMERIC_DRIFT count={len(drift)} allowlist={len(patterns)}")
    for item in drift:
        print(f"DRIFT {item}")
    if catboost_hits:
        print(f"CatBoost trong nội dung chương: {', '.join(catboost_hits)}", file=sys.stderr)
        return 1
    return 1 if drift else 0


if __name__ == "__main__":
    raise SystemExit(main())
