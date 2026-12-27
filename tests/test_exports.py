"""Tests for in-memory exports."""
from io import BytesIO
from zipfile import ZipFile
from PIL import Image
from inkify.exports import image_bytes, pdf_bytes, zip_bytes

def test_exports():
    """Exports contain the expected formats and page count."""
    pages = [Image.new("RGB", (100, 140), "white")] * 2
    assert image_bytes(pages[0]).startswith(b"\x89PNG")
    assert image_bytes(pages[0], "JPEG").startswith(b"\xff\xd8")
    assert pdf_bytes(pages, "A4").startswith(b"%PDF")
    with ZipFile(BytesIO(zip_bytes(pages))) as archive:
        assert len(archive.namelist()) == 2
