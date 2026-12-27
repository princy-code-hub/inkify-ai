from io import BytesIO
from zipfile import ZipFile, ZIP_DEFLATED
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
from .paper import POINTS

def image_bytes(image, format="PNG"):
    """Encode a page as PNG or JPEG and return its bytes."""
    output = BytesIO()
    image.save(output, format=format, **({"quality": 95} if format == "JPEG" else {}))
    return output.getvalue()

def pdf_bytes(pages, size):
    """Place rendered pages into a PDF with the selected physical dimensions."""
    output = BytesIO()
    w, h = POINTS[size]
    pdf = canvas.Canvas(output, pagesize=(w, h))
    for page in pages:
        pdf.drawImage(ImageReader(page), 0, 0, width=w, height=h)
        pdf.showPage()
    pdf.save()
    return output.getvalue()

def zip_bytes(pages):
    """Archive each rendered page as a PNG and return the archive bytes."""
    output = BytesIO()
    with ZipFile(output, "w", ZIP_DEFLATED) as archive:
        for index, page in enumerate(pages, 1):
            archive.writestr(f"page-{index}.png", image_bytes(page))
    return output.getvalue()
def word_bytes(pages, size):
    """Export the rendered notebook pages as full-page images in a Word document."""
    from docx import Document
    from docx.shared import Pt
    output = BytesIO()
    doc = Document()
    section = doc.sections[0]
    w, h = POINTS[size]
    section.page_width, section.page_height = Pt(w), Pt(h)
    section.top_margin = section.bottom_margin = Pt(18)
    section.left_margin = section.right_margin = Pt(18)
    for index, page in enumerate(pages):
        paragraph = doc.add_paragraph()
        paragraph.paragraph_format.page_break_before = bool(index)
        paragraph.paragraph_format.space_before = Pt(0)
        paragraph.paragraph_format.space_after = Pt(0)
        paragraph.add_run().add_picture(BytesIO(image_bytes(page, "JPEG")), width=Pt(w-48))
    doc.save(output)
    return output.getvalue()
def jpeg_archive(pages):
    """Package every rendered notebook page as a JPEG in a ZIP archive."""
    output = BytesIO()
    with ZipFile(output, "w", ZIP_DEFLATED) as archive:
        for index, page in enumerate(pages, 1):
            archive.writestr(f"inkify-page-{index}.jpg", image_bytes(page, "JPEG"))
    return output.getvalue()
