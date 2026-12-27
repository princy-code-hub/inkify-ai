"""Tests for semantic notebook layout."""
from inkify.structured_layout import parse_blocks, layout_document
from inkify.models import Settings
from inkify.fonts import load_font

def test_roles():
    """Sections and subquestions receive distinct roles."""
    blocks = parse_blocks("# Section A\n1. Explain the meter.\n(a) Describe its use.\n\nA paragraph.")
    assert [b.kind for b in blocks] == ["heading", "question", "subquestion", "paragraph"]

def test_ruled_baselines():
    """Structured text aligns with ruled paper and stays inside page margins."""
    settings = Settings()
    pages = layout_document("SECTION-A\n\n" + "1. Explain the instrument.\n"*100, "Exam", load_font, settings)
    assert len(pages) > 1
    for page in pages:
        for line in page:
            assert (line.baseline-settings.margin) % settings.line_spacing == 0
