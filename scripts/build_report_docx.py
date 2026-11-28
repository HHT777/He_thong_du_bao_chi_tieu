"""Build a formatted Word report draft/final from repository-owned sources."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

import yaml
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

ROOT = Path(__file__).resolve().parents[1]
SECTIONS = ROOT / "docs/report/sections"
OUTPUT = ROOT / "docs/report/Bao_cao_tieu_luan.docx"
BODY_FILES = (
    "mo_dau.md",
    "chuong_1.md",
    "chuong_2.md",
    "chuong_3.md",
    "chuong_4.md",
    "chuong_5.md",
    "ket_luan.md",
)
FIGURES = (
    ("01_usecase.png", "Sơ đồ use case UC01–UC10"),
    ("02_activity_nhap_giao_dich.png", "Luồng nhập giao dịch"),
    ("06_sequence_chay_du_bao_canh_bao.png", "Tương tác dự báo và cảnh báo"),
    ("08_sequence_dong_ky.png", "Tương tác đóng kỳ"),
    ("10_class_diagram.png", "Cấu trúc lớp và module"),
    ("13_dfd_muc0.png", "DFD mức 0"),
    ("16_bpmn_to_be.png", "Quy trình BPMN-style đề xuất"),
    ("18_trien_khai_docker.png", "Mô hình triển khai Docker (chưa xác nhận chạy)"),
)


def set_field(paragraph, instruction: str) -> None:
    """Insert a Word field that updates when the document opens."""
    run = paragraph.add_run()
    begin = OxmlElement("w:fldChar")
    begin.set(qn("w:fldCharType"), "begin")
    text = OxmlElement("w:instrText")
    text.set(qn("xml:space"), "preserve")
    text.text = instruction
    separate = OxmlElement("w:fldChar")
    separate.set(qn("w:fldCharType"), "separate")
    placeholder = OxmlElement("w:t")
    placeholder.text = "Cập nhật trường trong Word"
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    for element in (begin, text, separate, placeholder, end):
        run._r.append(element)


def add_caption(document: Document, label: str, title: str) -> None:
    """Create a Word sequence-numbered table or figure caption."""
    paragraph = document.add_paragraph(style="Caption")
    paragraph.add_run(f"{label} ")
    set_field(paragraph, f"SEQ {label} \\* ARABIC")
    paragraph.add_run(f". {title}")


def add_inline(paragraph, text: str) -> None:
    """Add inline code and placeholders, highlighting unresolved values."""
    pattern = re.compile(r"(<br>|TODO|\{\{.*?\}\}|`[^`]+`)")
    for part in pattern.split(text):
        if not part:
            continue
        if part == "<br>":
            paragraph.add_run().add_break()
            continue
        run = paragraph.add_run(part.strip("`") if part.startswith("`") else part)
        if part.startswith("{{") or "TODO" in part:
            from docx.enum.text import WD_COLOR_INDEX

            run.font.highlight_color = WD_COLOR_INDEX.YELLOW
        if part.startswith("`"):
            run.font.name = "Consolas"
            run.font.size = Pt(10)


def add_markdown(document: Document, path: Path) -> tuple[int, int]:
    """Render the project's small Markdown subset, including tables and images."""
    lines = path.read_text(encoding="utf-8").splitlines()
    index = 0
    table_count = 0
    figure_count = 0
    while index < len(lines):
        line = lines[index].strip()
        if not line:
            index += 1
            continue
        if (
            line.startswith("|")
            and index + 1 < len(lines)
            and re.match(r"^\|\s*:?-{3,}", lines[index + 1].strip())
        ):
            values = [
                [cell.strip() for cell in row.strip().strip("|").split("|")] for row in [line]
            ]
            index += 2
            while index < len(lines) and lines[index].strip().startswith("|"):
                values.append([cell.strip() for cell in lines[index].strip().strip("|").split("|")])
                index += 1
            table = document.add_table(rows=len(values), cols=max(map(len, values)))
            table.style = "Table Grid"
            for row_i, row in enumerate(values):
                for col_i, value in enumerate(row):
                    cell = table.cell(row_i, col_i)
                    cell.text = ""
                    add_inline(cell.paragraphs[0], value)
                    for run in cell.paragraphs[0].runs:
                        run.font.name = "Times New Roman"
                        run.font.size = Pt(11)
                        if row_i == 0:
                            run.bold = True
            table_count += 1
            if path.name != "uc_specs.md":
                add_caption(document, "Bảng", values[0][0] if values and values[0] else "Dữ liệu")
            continue
        if line.startswith("# "):
            document.add_heading(line[2:], level=1)
        elif line.startswith("## "):
            document.add_heading(line[3:], level=2)
        elif line.startswith("#### "):
            document.add_heading(line[5:], level=4)
        elif line.startswith("### "):
            document.add_heading(line[4:], level=3)
        elif line.startswith("- "):
            paragraph = document.add_paragraph(style="List Bullet")
            add_inline(paragraph, line[2:])
        elif line.startswith("!["):
            match = re.search(r"\(([^)]+)\)", line)
            if match:
                image = ROOT / match.group(1)
                if image.is_file():
                    document.add_picture(str(image), width=Cm(15.5))
                    figure_count += 1
                    add_caption(document, "Hình", match.group(1).replace("_", " "))
        else:
            paragraph = document.add_paragraph()
            paragraph.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            add_inline(paragraph, line)
        index += 1
    return table_count, figure_count


def main() -> int:
    """Create the requested DOCX, rejecting unresolved metadata in final mode."""
    parser = argparse.ArgumentParser(description="Dựng báo cáo tiểu luận DOCX")
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument("--draft", action="store_true")
    modes.add_argument("--final", action="store_true")
    args = parser.parse_args()
    metadata = yaml.safe_load((ROOT / "docs/report/project_meta.yaml").read_text(encoding="utf-8"))[
        "project"
    ]

    def find_todos(value: object, prefix: str = "") -> list[str]:
        if isinstance(value, dict):
            return [
                todo
                for key, item in value.items()
                for todo in find_todos(item, f"{prefix}.{key}" if prefix else key)
            ]
        if isinstance(value, list):
            return [
                todo
                for index, item in enumerate(value)
                for todo in find_todos(item, f"{prefix}[{index}]")
            ]
        return [prefix] if value == "TODO" else []

    placeholders = find_todos(metadata)
    images = [ROOT / "docs/report/figures" / name for name, _ in FIGURES]
    missing_images = [path for path in images if not path.is_file()]
    if args.final and (placeholders or missing_images):
        print(
            f"Không thể tạo bản cuối: placeholders={placeholders}; thiếu ảnh={missing_images}",
            file=sys.stderr,
        )
        return 2
    document = Document()
    section = document.sections[0]
    section.page_width = Cm(21)
    section.page_height = Cm(29.7)
    section.left_margin = Cm(3)
    section.right_margin = Cm(2)
    section.top_margin = Cm(2)
    section.bottom_margin = Cm(2)
    normal = document.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(13)
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    normal.paragraph_format.line_spacing = 1.3
    normal.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    for name in (
        "institution",
        "faculty",
        "semester",
        "group_name",
        "supervisor",
        "title",
        "report_date",
    ):
        paragraph = document.add_paragraph()
        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        add_inline(paragraph, str(metadata.get(name, "TODO")))
    document.add_page_break()
    document.add_heading("Kế hoạch chi tiết theo tuần", level=1)
    add_markdown(document, SECTIONS / "ke_hoach_tuan.md")
    document.add_page_break()
    document.add_heading("Mục lục", level=1)
    set_field(document.add_paragraph(), 'TOC \\o "1-3" \\h \\z \\u')
    document.add_heading("Danh mục hình", level=1)
    set_field(document.add_paragraph(), 'TOC \\h \\z \\c "Hình"')
    document.add_heading("Danh mục bảng", level=1)
    set_field(document.add_paragraph(), 'TOC \\h \\z \\c "Bảng"')
    document.add_page_break()
    figure_count = 0
    for filename in BODY_FILES:
        _, f = add_markdown(document, SECTIONS / filename)
        figure_count += f
        if filename == "chuong_2.md":
            for name, caption in FIGURES[:4]:
                image = ROOT / "docs/report/figures" / name
                if image.is_file():
                    document.add_picture(str(image), width=Cm(15.5))
                    figure_count += 1
                    add_caption(document, "Hình", caption)
        if filename == "chuong_3.md":
            for name, caption in FIGURES[4:]:
                image = ROOT / "docs/report/figures" / name
                if image.is_file():
                    document.add_picture(str(image), width=Cm(15.5))
                    figure_count += 1
                    add_caption(document, "Hình", caption)
    appendix_sources = (
        ROOT / "docs/report/generated/data_dictionary.md",
        ROOT / "docs/generated/test_report.md",
        ROOT / "docs/api.md",
    )
    document.add_heading("Phụ lục", level=1)
    document.add_heading("Đặc tả use case", level=2)
    add_markdown(document, SECTIONS / "uc_specs.md")
    for source in appendix_sources:
        if source.is_file() and source.suffix == ".md":
            document.add_heading(source.stem.replace("_", " "), level=2)
            add_markdown(document, source)
    document.add_heading("Tài liệu tham khảo", level=1)
    for item in yaml.safe_load((ROOT / "docs/report/references.yaml").read_text(encoding="utf-8"))[
        "references"
    ]:
        paragraph = document.add_paragraph()
        add_inline(
            paragraph,
            f"[{item['id']}] {item['citation']} — verified: {str(item['verified']).lower()}. {item['note']}",
        )
    footer = section.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_field(footer, "PAGE")
    settings = document.settings.element
    update = OxmlElement("w:updateFields")
    update.set(qn("w:val"), "true")
    settings.append(update)
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    document.save(OUTPUT)
    print(
        f"DOCX_CREATED {OUTPUT.relative_to(ROOT)} bytes={OUTPUT.stat().st_size} tables={len(document.tables)} figures={figure_count} placeholders={len(placeholders)}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
