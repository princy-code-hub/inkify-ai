"""Tests for figure extraction and placement."""
from io import BytesIO
from PIL import Image
from reportlab.pdfgen import canvas
from inkify.document_figures import extract_figures, sketch
from inkify.handwriting import render_notes
from inkify.models import Settings
from inkify.structured_layout import layout_document, PlacedFigure
from inkify.fonts import load_font

def test_vector_figure():
    """A PDF diagram becomes a sketch placed in the notebook."""
    data = BytesIO()
    pdf = canvas.Canvas(data)
    pdf.drawString(50, 750, "A diagram follows.")
    pdf.rect(100, 400, 200, 200)
    pdf.line(100, 400, 300, 600)
    pdf.save()
    text, figures = extract_figures(data.getvalue(), "PDF")
    assert figures and "[[FIGURE:1]]" in text
    layout = layout_document(text, "", load_font, Settings(), figures)
    assert any(isinstance(item, PlacedFigure) for page in layout for item in page)
    assert render_notes(text, Settings(), figures=figures)

def test_sketch():
    """Sketch conversion returns an RGB image."""
    assert sketch(Image.new("RGB", (100,100), "white")).mode == "RGB"
