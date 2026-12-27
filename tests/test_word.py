"""Tests for Word document import and export."""
from io import BytesIO
from docx import Document
from PIL import Image
from inkify.word_input import read_word
from inkify.exports import word_bytes

def test_word_import():
    """Headings, paragraphs and table cells retain reading order."""
    doc = Document()
    doc.add_heading("Chapter One", level=1)
    doc.add_paragraph("First paragraph.")
    doc.add_table(rows=1, cols=2).cell(0,0).text = "Cell value"
    data = BytesIO()
    doc.save(data)
    text = read_word(data.getvalue())
    assert text.index("Chapter One") < text.index("First paragraph.") < text.index("Cell value")

def test_word_export():
    """Rendered pages are embedded in a valid Word document."""
    data = word_bytes([Image.new("RGB", (1240,1754), "white")]*2, "A4")
    doc = Document(BytesIO(data))
    assert len(doc.inline_shapes) == 2
