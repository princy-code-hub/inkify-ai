"""Extract selectable PDF text with optional local OCR for scanned pages."""
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
import os
import subprocess
from pypdf import PdfReader
from .ocr_format import format_exam_text

def recognize_page(page):
    """Recognize embedded scan images using the local Windows OCR engine."""
    if os.name != "nt":
        raise ValueError("Local scan OCR currently requires Windows.")
    images = list(page.images)
    if not images:
        raise ValueError("This page has no extractable scan image.")
    script = Path(__file__).with_name("windows_ocr.ps1")
    parts = []
    with TemporaryDirectory(prefix="inkify-ocr-") as directory:
        for index, item in enumerate(images):
            image = item.image
            if image is None:
                continue
            image = image.convert("RGB")
            image.thumbnail((2500, 2500))
            path = Path(directory) / f"scan-{index}.png"
            image.save(path)
            result = subprocess.run(
                ["powershell.exe", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(script), "-ImagePath", str(path)],
                capture_output=True, encoding="utf-8", errors="replace", timeout=90,
                creationflags=subprocess.CREATE_NO_WINDOW,
            )
            if result.returncode:
                raise ValueError("Windows OCR failed. Check that an OCR language is installed. " + result.stderr[-300:])
            parts.append(result.stdout.strip())
    return "\n".join(parts)

def read_pdf(data, ocr=False):
    """Validate a PDF and extract text, optionally recognizing image-only pages locally."""
    if len(data) > 15 * 1024 * 1024:
        raise ValueError("PDF must be at most 15 MB.")
    try:
        reader = PdfReader(BytesIO(data))
        if reader.is_encrypted:
            raise ValueError("Encrypted PDFs are unsupported.")
        if len(reader.pages) > 100:
            raise ValueError("PDF must have at most 100 pages.")
        pages = []
        for page in reader.pages:
            text = page.extract_text() or ""
            if not text.strip() and ocr:
                text = format_exam_text(recognize_page(page))
            pages.append(text)
    except Exception as exc:
        raise ValueError("Could not read PDF: " + str(exc)) from exc
    if not any(p.strip() for p in pages):
        raise ValueError("No selectable text found. Enable local OCR for scanned PDFs.")
    return pages
