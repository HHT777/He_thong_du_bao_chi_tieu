"""Assemble the report Markdown from maintained sections and generated evidence."""

from __future__ import annotations

from pathlib import Path
import re
import json

import yaml

ROOT = Path(__file__).resolve().parents[1]
SECTIONS = ROOT / "docs/report/sections"
BODY = (
    "mo_dau.md",
    "chuong_1.md",
    "chuong_2.md",
    "chuong_3.md",
    "chuong_4.md",
    "chuong_5.md",
    "ket_luan.md",
)
FIGURES = {
    "chuong_2.md": (
        ("01_usecase.png", "Use case UC01–UC10"),
        ("02_activity_nhap_giao_dich.png", "Hoạt động nhập giao dịch"),
    ),
    "chuong_3.md": (
        ("16_bpmn_to_be.png", "Quy trình TO-BE (BPMN-style)"),
        ("erd.png", "Quan hệ dữ liệu nghiệp vụ"),
    ),
    "chuong_4.md": (
        ("stage_c_dashboard_1280.png", "Giao diện tổng quan — dữ liệu demo"),
        ("stage_c_alerts_1280.png", "Giao diện cảnh báo — dữ liệu demo"),
        ("stage_c_close-period_1280.png", "Giao diện đóng kỳ và đối chiếu — dữ liệu demo"),
    ),
}


def resolve_number_tokens(text: str) -> str:
    """Resolve report aliases from the provenance-bearing NUMBERS artifact."""
    aliases = yaml.safe_load((ROOT / "docs/report/number_aliases.yaml").read_text(encoding="utf-8"))
    numbers = json.loads((ROOT / "docs/generated/NUMBERS.json").read_text(encoding="utf-8"))
    values = numbers.get("numbers", numbers)

    def replace(match: re.Match[str]) -> str:
        alias = match.group(1)
        key = aliases[alias]
        record = values[key]
        value = record["value"] if isinstance(record, dict) else record
        if "wape" in alias:
            return f"{float(value):.2%}"
        if isinstance(value, (float, int)):
            return f"{value:.3f}"
        return str(value)

    return re.sub(r"\{\{\s*n\(['\"]([^'\"]+)['\"]\)\s*\}\}", replace, text)


def main() -> int:
    """Write the Markdown export from the same repository-owned report sources."""
    parts = [
        "<!-- Generated from maintained sections and result artifacts; do not edit this export. -->",
        "# Báo cáo tiểu luận",
        "",
        "> Bản dựng nháp; thông tin hành chính còn TODO và cần nhóm rà soát trước khi nộp.",
        "",
    ]
    for filename in BODY:
        parts.append(
            resolve_number_tokens((SECTIONS / filename).read_text(encoding="utf-8")).rstrip()
        )
        for image, caption in FIGURES.get(filename, ()):
            folder = "docs/screenshots" if image.startswith("stage_") else "docs/report/figures"
            image_path = f"{folder}/{image}"
            if (ROOT / image_path).is_file():
                parts.extend(["", f"![{caption}]({image_path})", ""])
        if filename == "chuong_5.md":
            summary = ROOT / "docs/generated/research_summary.md"
            if summary.is_file():
                parts.extend(["", summary.read_text(encoding="utf-8").rstrip(), ""])
    parts.extend(
        [
            "",
            "# Phụ lục",
            "",
            (SECTIONS / "phu_luc_tom_tat.md").read_text(encoding="utf-8").rstrip(),
        ]
    )

    references = yaml.safe_load((ROOT / "docs/report/references.yaml").read_text(encoding="utf-8"))[
        "references"
    ]
    verified = [item for item in references if item.get("verified")]
    parts.extend(["", "# Tài liệu tham khảo", ""])
    for index, item in enumerate(verified, start=1):
        parts.append(f"[{index}] {item['citation']} {item.get('url', '')}.")

    target = ROOT / "docs/report/bao_cao_tieu_luan.md"
    target.write_text("\n".join(parts) + "\n", encoding="utf-8")
    print(
        f"MARKDOWN_CREATED {target.relative_to(ROOT)} sections={len(BODY)} references={len(verified)}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
