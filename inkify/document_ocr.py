"""Optional local OCR backends and scan preprocessing."""
from io import BytesIO
from functools import lru_cache
from pathlib import Path
from tempfile import TemporaryDirectory
import os
import subprocess
from PIL import Image, ImageOps, ImageSequence
from .ocr_format import format_exam_text

ENGINES = ("Windows OCR", "Tesseract", "PaddleOCR", "PP-StructureV3")

def prepare_image(image, mode):
    """Improve contrast with Pillow or apply OpenCV deskewing and thresholding."""
    image = ImageOps.exif_transpose(image).convert("RGB")
    if image.width * image.height > 25_000_000:
        raise ValueError("Image exceeds 25 megapixels.")
    if mode == "Pillow":
        return ImageOps.autocontrast(ImageOps.grayscale(image)).convert("RGB")
    if mode == "OpenCV":
        import cv2
        import numpy as np
        gray = cv2.cvtColor(np.asarray(image), cv2.COLOR_RGB2GRAY)
        edges = cv2.Canny(gray, 50, 150)
        lines = cv2.HoughLinesP(edges, 1, np.pi / 180, 80, minLineLength=60, maxLineGap=10)
        angles = []
        if lines is not None:
            for line in lines:
                x1, y1, x2, y2 = line[0]
                angle = np.degrees(np.arctan2(y2-y1, x2-x1))
                if abs(angle) < 12:
                    angles.append(angle)
        if angles:
            angle = float(np.median(angles))
            h, w = gray.shape
            matrix = cv2.getRotationMatrix2D((w/2, h/2), angle, 1)
            gray = cv2.warpAffine(gray, matrix, (w,h), borderValue=255)
        gray = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)[1]
        return Image.fromarray(gray).convert("RGB")
    return image

def windows_image(image):
    """Run the bundled Windows OCR helper on a temporary local image."""
    if os.name != "nt":
        raise ValueError("Windows OCR requires Windows.")
    with TemporaryDirectory(prefix="inkify-ocr-") as folder:
        path = Path(folder) / "scan.png"
        image.thumbnail((2500,2500))
        image.save(path)
        result = subprocess.run(
            ["powershell.exe", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File",
             str(Path(__file__).with_name("windows_ocr.ps1")), "-ImagePath", str(path)],
            capture_output=True, encoding="utf-8", errors="replace", timeout=90,
            creationflags=subprocess.CREATE_NO_WINDOW)
        if result.returncode:
            raise ValueError("Windows OCR failed: " + result.stderr[-300:])
        return result.stdout

@lru_cache(maxsize=2)
def paddle_model(engine):
    """Initialize a CPU Paddle pipeline once per process for repeated pages."""
    if engine == "PaddleOCR":
        from paddleocr import PaddleOCR
        return PaddleOCR(lang="en", device="cpu", use_doc_orientation_classify=False,
                         use_doc_unwarping=False, use_textline_orientation=False)
    from paddleocr import PPStructureV3
    return PPStructureV3(device="cpu", lang="en", use_doc_orientation_classify=False,
                         use_doc_unwarping=False)

def recognize_image(image, engine, preprocessing="None"):
    """Extract text using the selected locally installed OCR engine."""
    try:
        image = prepare_image(image, preprocessing)
        if engine == "Windows OCR":
            return windows_image(image)
        if engine == "Tesseract":
            import pytesseract
            data = pytesseract.image_to_data(image, output_type=pytesseract.Output.DICT, timeout=120)
            lines = {}
            for i, word in enumerate(data["text"]):
                if word.strip():
                    key = tuple(data[k][i] for k in ("block_num","par_num","line_num"))
                    lines.setdefault(key, []).append(word)
            return "\n".join(" ".join(words) for words in lines.values())
        if engine == "PaddleOCR":
            import numpy as np
            model = paddle_model(engine)
            return "\n".join(t for result in model.predict(np.asarray(image)) for t in result["rec_texts"])
        if engine == "PP-StructureV3":
            import numpy as np
            model = paddle_model(engine)
            return "\n\n".join(result.markdown["markdown_texts"] for result in model.predict(np.asarray(image)))
        raise ValueError("Unknown OCR engine.")
    except ImportError as exc:
        detail = str(exc)
        if "Application Control" in detail or "DLL load failed" in detail:
            raise ValueError(f"{engine} could not load a native library: {detail}. Use Windows OCR or ask your administrator about the blocked library.") from exc
        raise ValueError(f"{engine} could not import {exc.name or 'a dependency'}: {detail}. Check the active Python environment and README.md.") from exc
    except Exception as exc:
        raise ValueError(f"{engine} failed: {exc}") from exc

def extract_document(data, kind, engine="Windows OCR", preprocessing="None", force_ocr=False, format_text=True):
    """Extract PDF or image pages using PyMuPDF for PDF rendering and optional OCR."""
    if len(data) > 15 * 1024 * 1024:
        raise ValueError("Upload must be at most 15 MB.")
    pages = []
    if kind == "PDF":
        try:
            import pymupdf
        except ImportError as exc:
            raise ValueError("Install PyMuPDF to use the document extractor.") from exc
        with pymupdf.open(stream=data, filetype="pdf") as doc:
            if doc.needs_pass or len(doc) > 100:
                raise ValueError("Encrypted PDFs and PDFs over 100 pages are unsupported.")
            for page in doc:
                text = "" if force_ocr else page.get_text("text", sort=True)
                if not text.strip():
                    pix = page.get_pixmap(matrix=pymupdf.Matrix(2,2), alpha=False)
                    image = Image.frombytes("RGB", (pix.width,pix.height), pix.samples)
                    text = recognize_image(image, engine, preprocessing)
                    if format_text and engine != "PP-StructureV3":
                        text = format_exam_text(text)
                pages.append(text)
    else:
        with Image.open(BytesIO(data)) as source:
            if source.width * source.height > 25_000_000:
                raise ValueError("Image exceeds 25 megapixels.")
            for i, frame in enumerate(ImageSequence.Iterator(source)):
                if i >= 100:
                    raise ValueError("Image has more than 100 frames.")
                text = recognize_image(frame.copy(), engine, preprocessing)
                pages.append(format_exam_text(text) if format_text and engine != "PP-StructureV3" else text)
    if not any(p.strip() for p in pages):
        raise ValueError("No text recognized. Try another engine or preprocessing mode.")
    return pages
