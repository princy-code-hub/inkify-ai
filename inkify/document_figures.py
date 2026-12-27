"""Extract text and figures in reading order from PDF and DOCX documents."""
from io import BytesIO
from PIL import Image, ImageOps, ImageFilter, ImageMath
from .pdf_input import read_pdf

def sketch(image):
    """Create a monochrome pencil-like version of a figure."""
    gray = ImageOps.grayscale(image.convert("RGB"))
    inverted = ImageOps.invert(gray).filter(ImageFilter.GaussianBlur(radius=5))
    return ImageMath.lambda_eval(lambda args: args["a"] * 255 / (args["b"] + 1), a=gray, b=ImageOps.invert(inverted)).convert("L").convert("RGB")

def extract_figures(data, kind, preprocessing="None"):
    """Return editable text with figure markers and a mapping of sketch images."""
    if len(data) > 15 * 1024 * 1024:
        raise ValueError("Document must be at most 15 MB.")
    if preprocessing not in ("None", "Pillow", "OpenCV"):
        raise ValueError("Unknown image preprocessing mode.")
    figures = {}
    parts = []

    def add_figure(image):
        """Store a sketch and return its document marker."""
        key = str(len(figures) + 1)
        image.thumbnail((1800,1800))
        figures[key] = sketch(image)
        return "[[FIGURE:" + key + "]]"

    if kind == "DOCX":
        from docx import Document
        from docx.table import Table
        doc = Document(BytesIO(data))
        for item in doc.iter_inner_content():
            if isinstance(item, Table):
                parts.extend(" | ".join(c.text for c in row.cells) for row in item.rows)
                continue
            if item.text.strip():
                prefix = "# " if item.style and item.style.name.startswith("Heading") else ""
                parts.append(prefix + item.text.strip())
            for blip in item._p.xpath(".//a:blip"):
                rid = blip.get("{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed")
                if rid and rid in doc.part.related_parts:
                    blob = doc.part.related_parts[rid].blob
                    with Image.open(BytesIO(blob)) as image:
                        parts.append(add_figure(image.copy()))
    elif kind == "PDF":
        import pymupdf
        with pymupdf.open(stream=data, filetype="pdf") as doc:
            if doc.needs_pass or len(doc) > 100:
                raise ValueError("Encrypted PDFs and PDFs over 100 pages are unsupported.")
            for page in doc:
                if not page.get_text("text", sort=True).strip():
                    from .scan_figures import scan_regions
                    from .ocr_format import format_exam_text
                    pix = page.get_pixmap(matrix=pymupdf.Matrix(2,2), alpha=False)
                    image = Image.frombytes("RGB", (pix.width,pix.height), pix.samples)
                    from .document_ocr import prepare_image
                    try:
                        image = prepare_image(image, preprocessing)
                    except ImportError as exc:
                        raise ValueError("OpenCV preprocessing requires requirements-ocr.txt.") from exc
                    lines, regions = scan_regions(image)
                    ordered = [(y, "text", text) for y, text in lines]
                    ordered.extend((y, "figure", crop) for y, crop in regions)
                    ordered.sort(key=lambda entry: entry[0])
                    buffer = []
                    for _, role, value in ordered:
                        if role == "text":
                            buffer.append(value)
                        else:
                            if buffer:
                                parts.append(format_exam_text("\n".join(buffer)))
                                buffer.clear()
                            parts.append(add_figure(value))
                    if buffer:
                        parts.append(format_exam_text("\n".join(buffer)))
                    continue
                items = []
                for block in page.get_text("dict")["blocks"]:
                    if block["type"] == 0:
                        text = "\n".join("".join(span["text"] for span in line["spans"]) for line in block["lines"]).strip()
                        if text:
                            items.append((block["bbox"][1], block["bbox"][0], text))
                    elif block["type"] == 1:
                        with Image.open(BytesIO(block["image"])) as image:
                            marker = add_figure(image.copy())
                        items.append((block["bbox"][1], block["bbox"][0], marker))
                # Capture vector diagrams such as graphs and circuit drawings.
                for rect in page.cluster_drawings():
                    if rect.width < 40 or rect.height < 35 or rect.get_area() > page.rect.get_area() * 0.8:
                        continue
                    pix = page.get_pixmap(matrix=pymupdf.Matrix(2,2), clip=rect, alpha=False)
                    image = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
                    items.append((rect.y0, rect.x0, add_figure(image)))
                parts.extend(item[2] for item in sorted(items, key=lambda item: (item[0], item[1])))
    else:
        raise ValueError("Only PDF and DOCX are supported.")
    return "\n\n".join(parts), figures
