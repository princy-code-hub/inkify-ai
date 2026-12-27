"""Tests for OCR formatting."""
from inkify.ocr_format import format_exam_text

def test_sections_and_questions():
    """Section labels and adjacent prompts get separate paragraphs."""
    result = format_exam_text("SECTION-B\nExplain the working of a\nvoltmeter. What is a CRO? Mention its uses.")
    assert "SECTION-B\n\nExplain" in result
    assert "a voltmeter." in result
    assert "\n\nWhat is a CRO?" in result
    assert "\n\nMention its uses." in result
