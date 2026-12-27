"""Tests for optional document processing without loading OCR models."""
from io import BytesIO
import pytest
from PIL import Image
from reportlab.pdfgen import canvas
from inkify.document_ocr import prepare_image, extract_document

def test_pillow_preprocessing():
    """Contrast preprocessing retains image dimensions."""
    image = Image.new("RGB", (100, 80), "white")
    assert prepare_image(image, "Pillow").size == image.size

def test_pdf_text_without_ocr():
    """Selectable PDF text can be extracted without starting an OCR engine."""
    pytest.importorskip("pymupdf")
    stream = BytesIO()
    pdf = canvas.Canvas(stream)
    pdf.drawString(50, 700, "Sample text")
    pdf.save()
    assert "Sample text" in extract_document(stream.getvalue(), "PDF")[0]

def test_size_limit():
    """Uploads above the limit are rejected."""
    with pytest.raises(ValueError, match="15 MB"):
        extract_document(b"x" * (15*1024*1024+1), "PDF")
