"""Create the 16:9 Vietnamese defense deck with speaker notes and traceable numbers."""

from __future__ import annotations

import json
from pathlib import Path

import yaml
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "docs/report/Slide.pptx"


def main() -> int:
    """Build a concise 12-slide deck; every research value resolves through NUMBERS."""
    aliases = yaml.safe_load((ROOT / "docs/report/number_aliases.yaml").read_text(encoding="utf-8"))
    numbers = json.loads((ROOT / "docs/generated/NUMBERS.json").read_text(encoding="utf-8"))

    def n(alias: str, digits: int = 3) -> str:
        entry = numbers[aliases[alias]]
        value = entry["value"]
        return f"{value:.{digits}f}" if isinstance(value, (float, int)) else str(value)

    slides = [
        (
            "Quản lý ngân sách cần cảnh báo sớm",
            [
                "Nguyên mẫu hỗ trợ ghi nhận, dự báo, cảnh báo và đối chiếu.",
                "Mục tiêu là hỗ trợ quyết định, không tự động quyết định thay người dùng.",
            ],
            "Bối cảnh, phạm vi và giới hạn lấy từ docs/report/sections/mo_dau.md.",
        ),
        (
            "Đề tài bao phủ ba chuẩn đầu ra",
            [
                "LO1: quy trình, chuyển giao, tích hợp.",
                "LO2: thông tin và công cụ hỗ trợ ra quyết định.",
                "LO3: đề xuất quản lý vận hành; lợi ích chưa được đo.",
            ],
            "Nguồn: docs/report/sections/mo_dau.md.",
        ),
        (
            "Quy trình chuyển từ kiểm tra thủ công sang đối chiếu có truy vết",
            [
                "AS-IS trong tài liệu gốc là giả thuyết chưa khảo sát.",
                "TO-BE: mở kỳ → nhập chi → dự báo → cảnh báo → quyết định → đóng kỳ.",
                "Đối chiếu giữ cả hai định nghĩa vượt BR18.",
            ],
            "Nguồn: docs/report/diagrams/15_bpmn_as_is.puml, 16_bpmn_to_be.puml; docs/rules/BR.md.",
        ),
        (
            "Mười use case liên kết vận hành với kiểm soát",
            [
                "Đặt hạn mức và ghi/sửa giao dịch.",
                "Theo dõi tổng quan, dự báo, cảnh báo và rà soát.",
                "Đóng kỳ, đối chiếu và truy vết quyết định.",
            ],
            "Nguồn: docs/rules/UC.md; docs/report/diagrams/01_usecase.puml.",
        ),
        (
            "Phân lớp tách API, nghiệp vụ và dữ liệu",
            [
                "Web gọi FastAPI router rồi service.",
                "Quy tắc thuần ở app/domain; SQLite lưu nghiệp vụ.",
                "Lõi khoa học cung cấp dự báo qua forecast service.",
            ],
            "Nguồn: docs/report/diagrams/17_kien_truc_phan_lop.puml, 10_class_diagram.puml.",
        ),
        (
            "Dữ liệu giữ lịch sử thay vì ghi đè",
            [
                "10 bảng ORM được đối chiếu migration SQLite.",
                "Hạn mức, revision và quyết định có trigger chặn UPDATE/DELETE.",
                "Snapshot giúp truy ngược đầu vào cảnh báo.",
            ],
            "Nguồn: docs/report/generated/data_dictionary.md; docs/report/generated/erd.puml.",
        ),
        (
            "LR là mô hình active theo quyết định đã khóa",
            [
                "So sánh dùng cùng giao thức đánh giá và tập dữ liệu.",
                "WAPE LR S0 ngày 20: " + n("rq1.s0.lr.wape20") + ".",
                "Kết quả mô phỏng chỉ áp dụng cho các kịch bản đã tạo.",
            ],
            "Số liệu: docs/generated/NUMBERS.json khóa " + aliases["rq1.s0.lr.wape20"] + ".",
        ),
        (
            "S0 không cho thấy lợi thế rõ của cây so với LR",
            [
                "WAPE RF ngày 20: " + n("rq1.s0.rf.wape20") + ".",
                "WAPE XGB ngày 20: " + n("rq1.s0.xgb.wape20") + ".",
                "Không kết luận tốt hơn nếu CI cặp chứa 0.",
            ],
            "Số liệu: docs/generated/NUMBERS.json; diễn giải theo docs/decisions/005* và 007*.",
        ),
        (
            "Chi phí cảnh báo phải so với baseline",
            [
                "LR k=3: " + n("rq2.s0.lr.cost3") + ".",
                "Luôn cảnh báo: "
                + n("rq2.s0.always.cost3")
                + "; không bao giờ: "
                + n("rq2.s0.never.cost3")
                + ".",
                "Diễn giải chỉ trong kịch bản mô phỏng đã tạo.",
            ],
            "Số liệu: docs/generated/NUMBERS.json các khóa "
            + ", ".join(
                aliases[k] for k in ("rq2.s0.lr.cost3", "rq2.s0.always.cost3", "rq2.s0.never.cost3")
            )
            + ".",
        ),
        (
            "Berka là kiểm chứng ngoại suy có giới hạn",
            [
                "Đây là dòng tiền ra ngân hàng Séc lịch sử, không phải chi tiêu hộ gia đình.",
                "Giao dịch thưa, không phân loại; ngân sách chỉ là đại diện.",
                "Mô hình cây tốt hơn LR ở một số phép đo, nhưng active vẫn LR theo quyết định 012.",
            ],
            "Nguồn: docs/generated/external_validation.md; artifacts/results/external_berka.json; docs/decisions/012-p3-real-data-finding.md.",
        ),
        (
            "Vận hành cần giám sát dữ liệu và lỗi",
            [
                "Theo dõi migration, lỗi API, forecast và thời gian xử lý.",
                "CSV/ngân hàng/ví là đề xuất chưa hiện thực.",
                "Docker build/run chưa được xác nhận nếu môi trường không có daemon.",
            ],
            "Nguồn: docs/security.md; docs/report/sections/chuong_3.md.",
        ),
        (
            "Kết luận: nguyên mẫu có truy vết, kết quả cần được giới hạn đúng phạm vi",
            [
                "Không có bằng chứng về cải thiện hành vi hay lợi ích kinh tế.",
                "Cần người dùng xác nhận thông tin hành chính và rà tài liệu tham khảo.",
                "Roadmap kiểm chứng với người dùng là đề xuất chưa hiện thực.",
            ],
            "Nguồn: docs/report/sections/ket_luan.md; docs/report/references.yaml.",
        ),
    ]
    presentation = Presentation()
    presentation.slide_width = Inches(13.333)
    presentation.slide_height = Inches(7.5)
    blank = presentation.slide_layouts[6]
    for index, (title, bullets, source) in enumerate(slides, start=1):
        slide = presentation.slides.add_slide(blank)
        background = slide.background.fill
        background.solid()
        background.fore_color.rgb = RGBColor(246, 248, 251)
        title_box = slide.shapes.add_textbox(Inches(0.7), Inches(0.45), Inches(11.9), Inches(0.9))
        title_frame = title_box.text_frame
        title_frame.text = title
        title_frame.paragraphs[0].font.name = "Arial"
        title_frame.paragraphs[0].font.size = Pt(28)
        title_frame.paragraphs[0].font.bold = True
        image_name = {
            3: "01_usecase.png",
            5: "17_kien_truc_phan_lop.png",
            6: "erd.png",
            7: "report_metrics.png",
        }.get(index)
        image = ROOT / "docs/report/figures" / image_name if image_name else None
        if image_name == "report_metrics.png":
            image = ROOT / "docs/generated/report_metrics.png"
        has_image = bool(image and image.is_file())
        body_width = 7.1 if has_image else 11.3
        body = slide.shapes.add_textbox(
            Inches(1.0), Inches(1.7), Inches(body_width), Inches(4.3)
        ).text_frame
        body.clear()
        for item in bullets:
            paragraph = body.add_paragraph()
            paragraph.text = item
            paragraph.level = 0
            paragraph.font.name = "Arial"
            paragraph.font.size = Pt(22)
            paragraph.space_after = Pt(18)
        if has_image:
            slide.shapes.add_picture(str(image), Inches(8.3), Inches(2.35), width=Inches(4.3))
        footer = slide.shapes.add_textbox(
            Inches(0.7), Inches(6.95), Inches(11.9), Inches(0.25)
        ).text_frame
        footer.text = f"Dữ liệu mô phỏng, khi áp dụng chỉ cho kịch bản đã tạo.  •  {index}/12"
        footer.paragraphs[0].font.name = "Arial"
        footer.paragraphs[0].font.size = Pt(10)
        note = slide.notes_slide.notes_text_frame
        note.text = f"Ghi chú thuyết trình: {title}. {source}"
        if len(bullets) > 4:
            raise AssertionError(f"Slide {index} vượt quá 4 gạch đầu dòng")
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    presentation.save(OUTPUT)
    print(
        f"PPTX_CREATED slides={len(presentation.slides)} bytes={OUTPUT.stat().st_size} notes={sum(bool(s.notes_slide.notes_text_frame.text) for s in presentation.slides)}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
