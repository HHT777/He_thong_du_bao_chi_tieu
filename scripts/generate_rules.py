"""Copy business rules and use cases verbatim from the original report."""

from pathlib import Path

from docx import Document


root = Path(__file__).resolve().parents[1]
doc = Document(root / "legacy" / "Bao_cao_do_an.docx")
out = root / "docs" / "rules"

br = [
    "# Quy tắc nghiệp vụ",
    "",
    "Nguồn: `legacy/Bao_cao_do_an.docx`, bảng quy tắc nghiệp vụ. Nội dung chép nguyên văn.",
    "",
    "| Mã | Nội dung | Trạng thái |",
    "| --- | --- | --- |",
]
for row in doc.tables[0].rows[1:]:
    cells = [cell.text.strip().replace("\n", "<br>") for cell in row.cells]
    br.append("| " + " | ".join(cells) + " |")
(out / "BR.md").write_text("\n".join(br) + "\n", encoding="utf-8")

uc = [
    "# Use case",
    "",
    "Nguồn: `legacy/Bao_cao_do_an.docx`, bảng use case và mục đặc tả UC01, UC02, UC07, UC09. Nội dung chép nguyên văn.",
    "",
    "| Mã | Use case | Quy tắc liên quan |",
    "| --- | --- | --- |",
]
for row in doc.tables[1].rows[1:]:
    cells = [cell.text.strip().replace("\n", "<br>") for cell in row.cells]
    uc.append("| " + " | ".join(cells) + " |")
uc.extend(["", "## Đặc tả đầy đủ", ""])
selected = {"UC01", "UC02", "UC07", "UC09"}
copying = False
for paragraph in doc.paragraphs:
    value = paragraph.text.strip()
    if value.startswith("UC") and " – " in value:
        copying = value[:4] in selected
        if copying:
            uc.extend(["### " + value, ""])
        continue
    if copying:
        if paragraph.style.name.startswith("Heading"):
            copying = False
        elif value:
            uc.append(value + "  ")
            if value.startswith("Hậu điều kiện:"):
                uc.append("")
                copying = False
(out / "UC.md").write_text("\n".join(uc) + "\n", encoding="utf-8")
