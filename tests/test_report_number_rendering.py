"""Regression check for rendering traceable numeric aliases in Word tables."""

from docx import Document

from scripts import build_report_docx


def test_report_number_alias_inside_code_span_is_resolved(monkeypatch):
    """Aliases remain readable when their Markdown source is code-formatted."""
    monkeypatch.setattr(build_report_docx, "NUMBER_ALIASES", {"rq1.s0.lr.wape20": "value"})
    monkeypatch.setattr(build_report_docx, "NUMBER_VALUES", {"value": {"value": 0.0548529}})
    paragraph = Document().add_paragraph()

    build_report_docx.add_inline(paragraph, "`{{ n('rq1.s0.lr.wape20') }}`")

    assert paragraph.text == "5.49%"
    assert "{{ n(" not in paragraph.text
