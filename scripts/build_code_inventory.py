"""Generate the report code inventory from Python AST docstrings."""

from __future__ import annotations

import ast
from collections import defaultdict
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def layer(path: Path) -> str:
    """Classify a source path into the report's architecture layers."""
    relative = path.relative_to(ROOT).as_posix()
    if relative.startswith("src/ngansach/"):
        return "ngansach — lõi khoa học"
    for name in ("db/models", "domain", "services", "routers", "schemas"):
        if relative.startswith(f"app/{name}/") or relative == f"app/{name}.py":
            return name
    return "app — tầng ứng dụng khác"


def main() -> int:
    """Write inventory entries for classes, functions, dataclasses, and models."""
    groups: dict[str, list[dict[str, str]]] = defaultdict(list)
    totals = {"class": 0, "function": 0, "undocumented_functions": 0}
    for base in (ROOT / "app", ROOT / "src" / "ngansach"):
        for path in sorted(base.rglob("*.py")):
            if "__pycache__" in path.parts:
                continue
            tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
            rel = path.relative_to(ROOT).as_posix()
            for node in ast.walk(tree):
                if isinstance(node, ast.ClassDef):
                    totals["class"] += 1
                    kind = (
                        "model"
                        if any(
                            isinstance(item, ast.Assign)
                            and any(
                                isinstance(target, ast.Name) and target.id == "__tablename__"
                                for target in item.targets
                            )
                            for item in node.body
                        )
                        else "class"
                    )
                    if any(
                        isinstance(item, ast.Call)
                        and isinstance(item.func, ast.Name)
                        and item.func.id == "dataclass"
                        for decorator in node.decorator_list
                        for item in ast.walk(decorator)
                    ):
                        kind = "dataclass"
                    doc = ast.get_docstring(node) or "không có mô tả"
                    groups[layer(path)].append(
                        {
                            "kind": kind,
                            "name": node.name,
                            "file": rel,
                            "description": doc.splitlines()[0],
                            "br": ", ".join(
                                sorted(set(__import__("re").findall(r"\bBR\d{2}\b", doc)))
                            )
                            or "—",
                        }
                    )
                elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    totals["function"] += 1
                    doc = ast.get_docstring(node)
                    if not doc:
                        totals["undocumented_functions"] += 1
                    groups[layer(path)].append(
                        {
                            "kind": "function",
                            "name": node.name,
                            "file": rel,
                            "description": (doc or "không có mô tả").splitlines()[0],
                            "br": ", ".join(
                                sorted(set(__import__("re").findall(r"\bBR\d{2}\b", doc or "")))
                            )
                            or "—",
                        }
                    )
    order = [
        "db/models",
        "domain",
        "services",
        "routers",
        "schemas",
        "ngansach — lõi khoa học",
        "app — tầng ứng dụng khác",
    ]
    content = [
        "# Kiểm kê mã nguồn cho mô hình lớp",
        "",
        "Sinh tự động từ AST; mô tả và mã BR được lấy nguyên từ docstring. Mục thiếu docstring ghi rõ `không có mô tả`.",
        "",
        f"Tổng: {totals['class']} lớp/model/dataclass; {totals['function']} hàm/phương thức; {totals['undocumented_functions']} hàm không có docstring.",
        "",
        "| Loại | Tên | Tệp | Mô tả | BR trong docstring |",
        "|---|---|---|---|---|",
    ]
    for group in order:
        content.extend(["", f"## {group}", ""])
        for item in sorted(groups.get(group, []), key=lambda row: (row["file"], row["name"])):
            description = item["description"].replace("|", "\\|")
            content.append(
                f"| {item['kind']} | `{item['name']}` | `{item['file']}` | "
                f"{description} | {item['br']} |"
            )
    (ROOT / "docs/report/code_inventory.md").write_text("\n".join(content) + "\n", encoding="utf-8")
    print(
        f"INVENTORY classes={totals['class']} functions={totals['function']} undocumented_functions={totals['undocumented_functions']}"
    )
    for group in order:
        print(
            f"{group}: classes={sum(i['kind'] != 'function' for i in groups.get(group, []))} functions={sum(i['kind'] == 'function' for i in groups.get(group, []))} undocumented={sum(i['kind'] == 'function' and i['description'] == 'không có mô tả' for i in groups.get(group, []))}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
