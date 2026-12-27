"""Read Word documents without losing paragraph and table order."""
from io import BytesIO
from docx import Document
from docx.table import Table

def read_word(data):
    """Extract editable text from a DOCX file, including table cells."""
    if len(data) > 15 * 1024 * 1024:
        raise ValueError("Word documents must be at most 15 MB.")
    try:
        doc = Document(BytesIO(data))
        parts = []
        for item in doc.iter_inner_content():
            if isinstance(item, Table):
                for row in item.rows:
                    parts.append(" | ".join(cell.text for cell in row.cells))
            else:
                text = item.text.strip()
                if text and item.style and item.style.name.startswith("Heading"):
                    text = "# " + text
                if text:
                    parts.append(text)
        text = "\n\n".join(parts)
        if not text.strip():
            raise ValueError("No text found. Image-only Word files require OCR first.")
        return text
    except Exception as exc:
        raise ValueError("Could not read Word document: " + str(exc)) from exc
