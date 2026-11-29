"""Build a formatted Word report draft/final from repository-owned sources."""

from __future__ import annotations

import argparse
import json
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
REPORT_FIGURES = {
    "chuong_2.md": (
        ("docs/report/figures/01_usecase.png", "Use case UC01–UC10"),
        ("docs/report/figures/02_activity_nhap_giao_dich.png", "Hoạt động nhập giao dịch"),
    ),
    "chuong_3.md": (
        ("docs/report/figures/16_bpmn_to_be.png", "Quy trình TO-BE (BPMN-style)"),
        ("docs/report/figures/erd.png", "Quan hệ dữ liệu nghiệp vụ"),
    ),
    "chuong_4.md": (
        ("docs/screenshots/stage_c_dashboard_1280.png", "Giao diện tổng quan — dữ liệu demo"),
        ("docs/screenshots/stage_c_alerts_1280.png", "Giao diện cảnh báo — dữ liệu demo"),
        (
            "docs/screenshots/stage_c_close-period_1280.png",
            "Giao diện đóng kỳ và đối chiếu — dữ liệu demo",
        ),
    ),
}
NUMBER_ALIASES: dict[str, str] = {}
NUMBER_VALUES: dict[str, object] = {}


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
    """Render supported Markdown, resolving numeric aliases from traceable JSON."""
    pattern = re.compile(r"(<br>|TODO|\{\{\s*n\(['\"][^'\"]+['\"]\)\s*\}\}|`[^`]+`|\*\*.+?\*\*)")
    for part in pattern.split(text):
        if not part:
            continue
        if part == "<br>":
            paragraph.add_run().add_break()
            continue
        number = re.fullmatch(r"\{\{\s*n\(['\"]([^'\"]+)['\"]\)\s*\}\}", part.strip("`"))
        if number:
            alias = number.group(1)
            key = NUMBER_ALIASES.get(alias)
            value = NUMBER_VALUES.get(key, part)
            if isinstance(value, dict):
                value = value.get("value", part)
            if isinstance(value, (int, float)) and ".wape" in alias:
                value = f"{value * 100:.2f}%"
            elif isinstance(value, float):
                value = f"{value:.3f}"
            paragraph.add_run(str(value))
            continue
        if part.startswith("**"):
            paragraph.add_run(part[2:-2]).bold = True
            continue
        run = paragraph.add_run(part.strip("`") if part.startswith("`") else part)
        if part == "TODO":
            from docx.enum.text import WD_COLOR_INDEX

            run.font.highlight_color = WD_COLOR_INDEX.YELLOW
        if part.startswith("`"):
            run.font.name = "Times New Roman"
            run.font.size = Pt(13)


def add_markdown(document: Document, path: Path) -> tuple[int, int]:
    """Render the project's small Markdown subset, including tables and images."""
    lines = path.read_text(encoding="utf-8").splitlines()
    index = 0
    current_heading = path.stem.replace("_", " ")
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
                row_element = table.rows[row_i]._tr
                if row_i == 0:
                    header = OxmlElement("w:tblHeader")
                    header.set(qn("w:val"), "true")
                    row_element.get_or_add_trPr().append(header)
                row_element.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
                for col_i, value in enumerate(row):
                    cell = table.cell(row_i, col_i)
                    cell.text = ""
                    add_inline(cell.paragraphs[0], value)
                    for run in cell.paragraphs[0].runs:
                        run.font.name = "Times New Roman"
                        run.font.size = Pt(13)
                        if row_i == 0:
                            run.bold = True
            table_count += 1
            if path.name != "uc_specs.md":
                add_caption(document, "Bảng", current_heading)
            continue
        if line.startswith("# "):
            current_heading = line[2:]
            document.add_heading(current_heading, level=1)
        elif line.startswith("## "):
            current_heading = line[3:]
            document.add_heading(current_heading, level=2)
        elif line.startswith("#### "):
            current_heading = line[5:]
            document.add_heading(current_heading, level=4)
        elif line.startswith("### "):
            current_heading = line[4:]
            document.add_heading(current_heading, level=3)
        elif line.startswith("- "):
            paragraph = document.add_paragraph(style="List Bullet")
            add_inline(paragraph, line[2:])
        elif line.startswith("!["):
            match = re.search(r"\(([^)]+)\)", line)
            if match:
                image = ROOT / match.group(1)
                if image.is_file():
                    from PIL import Image

                    with Image.open(image) as source_image:
                        width_px, height_px = source_image.size
                    width_cm = 7.5 if "screenshots" in image.parts else 15.5
                    if height_px > width_px and "screenshots" not in image.parts:
                        width_cm = 14.0
                    document.add_picture(str(image), width=Cm(width_cm))
                    figure_count += 1
                    add_caption(document, "Hình", line[2 : line.index("]")])
        else:
            paragraph = document.add_paragraph()
            paragraph.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            add_inline(paragraph, line)
        index += 1
    return table_count, figure_count


def add_weekly_summary(document: Document) -> None:
    """Keep the required weekly plan compact while retaining the generated source."""
    document.add_heading("Kế hoạch chi tiết theo tuần", level=1)
    source = (SECTIONS / "ke_hoach_tuan.md").read_text(encoding="utf-8")
    for line in source.splitlines():
        if not re.match(r"^\|\s*\d{4}-W\d{2}\s*\|", line):
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        themes = re.sub(r"\s*\(\d+ bản ghi\)", "", cells[1])
        paragraph = document.add_paragraph(style="List Bullet")
        add_inline(paragraph, f"{cells[0]}: {themes}.")
    document.add_paragraph(
        "Phân công, mức hoàn thành cá nhân và nhận xét GVHD: TODO — nhóm bổ sung theo thông tin đã xác nhận."
    )


def main() -> int:
    """Create the requested DOCX, rejecting unresolved metadata in final mode."""
    parser = argparse.ArgumentParser(description="Dựng báo cáo tiểu luận DOCX")
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument("--draft", action="store_true")
    modes.add_argument("--final", action="store_true")
    parser.add_argument("--final-layout", action="store_true", help="dựng báo cáo học thuật P7")
    args = parser.parse_args()
    global SECTIONS, OUTPUT, REPORT_FIGURES
    if args.final_layout:
        SECTIONS = ROOT / "docs/report/final_sections"
        OUTPUT = ROOT / "docs/report/Bao_cao_tieu_luan_FINAL.docx"
        REPORT_FIGURES = {}
    global NUMBER_ALIASES, NUMBER_VALUES
    NUMBER_ALIASES = yaml.safe_load(
        (ROOT / "docs/report/number_aliases.yaml").read_text(encoding="utf-8")
    )
    NUMBER_VALUES = json.loads((ROOT / "docs/generated/NUMBERS.json").read_text(encoding="utf-8"))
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
    for style_name in (
        "Heading 1",
        "Heading 2",
        "Heading 3",
        "Heading 4",
        "Caption",
        "List Bullet",
    ):
        style = document.styles[style_name]
        style.font.name = "Times New Roman"
        style.font.size = Pt(13)
        style._element.get_or_add_rPr().get_or_add_rFonts().set(qn("w:eastAsia"), "Times New Roman")
        style.paragraph_format.line_spacing = 1.3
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
    if args.final_layout:
        add_markdown(document, SECTIONS / "ke_hoach_tuan.md")
    else:
        add_weekly_summary(document)
    document.add_page_break()
    document.add_paragraph("Mục lục", style="Normal").runs[0].bold = True
    set_field(document.add_paragraph(), 'TOC \\o "1-1" \\h \\z \\u')
    document.add_paragraph("Danh mục hình", style="Normal").runs[0].bold = True
    set_field(document.add_paragraph(), 'TOC \\h \\z \\c "Hình"')
    document.add_paragraph("Danh mục bảng", style="Normal").runs[0].bold = True
    set_field(document.add_paragraph(), 'TOC \\h \\z \\c "Bảng"')
    document.add_page_break()
    figure_count = 0
    for filename in BODY_FILES[:-1] if args.final_layout else BODY_FILES:
        _, f = add_markdown(document, SECTIONS / filename)
        figure_count += f
        for image_name, caption in REPORT_FIGURES.get(filename, ()):
            image = ROOT / image_name
            if image.is_file():
                from PIL import Image

                with Image.open(image) as source_image:
                    width_px, height_px = source_image.size
                width_cm = 7.5 if "screenshots" in image.parts else 15.5
                if height_px > width_px and "screenshots" not in image.parts:
                    width_cm = 14.0
                document.add_picture(str(image), width=Cm(width_cm))
                figure_count += 1
                add_caption(document, "Hình", caption)
        if filename == "chuong_5.md" and not args.final_layout:
            summary = ROOT / "docs/generated/research_summary.md"
            if summary.is_file():
                add_markdown(document, summary)
    document.add_heading("Phụ lục", level=1)
    add_markdown(document, SECTIONS / "phu_luc_tom_tat.md")
    document.add_heading("Tài liệu tham khảo", level=1)
    verified_references = [
        item
        for item in yaml.safe_load(
            (ROOT / "docs/report/references.yaml").read_text(encoding="utf-8")
        )["references"]
        if item.get("verified")
    ]
    for index, item in enumerate(verified_references, start=1):
        paragraph = document.add_paragraph()
        add_inline(paragraph, f"[{index}] {item['citation']} {item.get('url', '')}.")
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
