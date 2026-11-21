"""Extract text from the original Office files for a reproducible P0 audit."""

from pathlib import Path

from docx import Document
from pptx import Presentation


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "legacy" if (ROOT / "legacy").exists() else ROOT
DEST = ROOT / "docs" / "generated"
DEST.mkdir(parents=True, exist_ok=True)

for name in ("Bao_cao_do_an.docx", "Bao_cao_tong_the_quan_ly_ngan_sach.docx"):
    document = Document(SOURCE / name)
    lines = []
    for index, paragraph in enumerate(document.paragraphs, 1):
        if paragraph.text.strip():
            lines.append(f"P{index} [{paragraph.style.name}] {paragraph.text}")
    for table_index, table in enumerate(document.tables, 1):
        for row_index, row in enumerate(table.rows, 1):
            lines.append(
                f"T{table_index}R{row_index} "
                + " | ".join(cell.text.replace("\n", " / ") for cell in row.cells)
            )
    (DEST / f"{name}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")

presentation = Presentation(SOURCE / "Slide_do_an.pptx")
lines = []
for slide_index, slide in enumerate(presentation.slides, 1):
    for shape_index, shape in enumerate(slide.shapes, 1):
        if shape.has_text_frame and shape.text.strip():
            lines.append(f"S{slide_index}O{shape_index} {shape.text.replace(chr(10), ' / ')}")
        if shape.has_table:
            for row_index, row in enumerate(shape.table.rows, 1):
                lines.append(
                    f"S{slide_index}T{shape_index}R{row_index} "
                    + " | ".join(cell.text for cell in row.cells)
                )
(DEST / "Slide_do_an.pptx.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
