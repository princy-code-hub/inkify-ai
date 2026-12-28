# Inkify AI

Inkify converts PDF and Word documents into customizable handwritten-style notebook pages. A separate study assistant summarizes pasted educational text locally.

## Run on Windows

Install Python 3.12 or higher version, open the project folder in VS Code and run

```powershell
py -3.12 -m venv .venv312
.\.venv312\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv312\Scripts\python.exe -m streamlit run app.py
```

Open the local address shown in the terminal. Stop the server with Ctrl+C. Existing environments can be reused.

## Use

1. Upload a PDF or DOCX up to 15 MB and select Import document.
2. Review the extracted text and correct any OCR errors.
3. Choose one of 11 handwriting styles, paper and ink settings.
4. Generate handwritten notes and preview each page.
5. Download PDF, Word or the selected JPEG. For multiple pages, download the JPEG ZIP.

Word exports contain page images for consistent handwriting appearance. They are not editable as ordinary Word text. Legacy .doc files should be saved as .docx first. Tables are extracted as text rows. Detected images and graphs are converted to pencil-style sketches and placed near the corresponding text.

## Scanned PDFs

Windows OCR runs locally on Windows. The optional Tesseract and Paddle engines require separate installation. Install additional Python packages with

```powershell
.\.venv312\Scripts\python.exe -m pip install -r requirements-ocr.txt
```

Tesseract also needs its executable installed and available on PATH. For Paddle, follow the [official installation guide](https://www.paddleocr.ai/latest/en/version3.x/paddlepaddle_installation.html) and install `requirements-paddle.txt` plus a compatible PaddlePaddle build. On this computer, Windows Application Control blocked Paddle's native library during testing. Windows OCR remains available.

## Study assistant

Paste text into the Study material field and select Create study notes. Local results use sentence ranking and keyword extraction. Review them against the source. 

## Project map

| Module | Purpose |
| --- | --- |
| app.py | Streamlit interface |
| inkify/word_input.py | DOCX paragraph and table extraction |
| inkify/pdf_input.py | PDF text and Windows OCR |
| inkify/document_ocr.py | Optional OCR engines and image preprocessing |
| inkify/structured_layout.py | Headings, questions and pagination |
| inkify/handwriting.py | Render notebook pages |
| inkify/exports.py | PDF, Word and image exports |
| inkify/study_assistant.py | Local study notes |
| assets/fonts | Fonts and individual license files |

## Tests

```powershell
.\.venv312\Scripts\python.exe -m pytest -q
```

Function docstrings describe the processing steps. OCR and handwriting are approximations. Check extracted text, formulas and layout before sharing.

## Figures and graphs

Figures are converted to pencil sketches automatically during import. Review the sketch previews and the FIGURE markers in the text editor. Remove a marker to omit its image. PDF vector drawings and embedded images and DOCX inline images are supported. Windows OCR attempts to locate figures in scanned PDFs by masking recognized words. Detection is approximate and may miss diagrams or include noise. Sketches retain the source geometry as raster images and are included in PDF, Word and JPEG exports.

## Image preprocessing

The Image preprocessing dropdown applies to scanned PDF pages before OCR and figure detection. Choose None, Pillow for contrast enhancement, or OpenCV for deskewing and thresholding. OpenCV requires requirements-ocr.txt. Generated documents contain only pencil-style figure conversions. The original figure is not embedded in the output.
