# Inkify AI user guide

1. Start Streamlit using the command in README.md.
2. Upload a PDF or DOCX and select Import document.
3. Review the extracted text. For scanned PDFs, choose Windows OCR on Windows.
4. Select a handwriting style in the sidebar. Compare styles in the sidebar preview.
5. Adjust the notebook settings and generate notes.
6. Navigate the preview and download PDF, Word or JPEG. Download the JPEG ZIP for all pages.

The study assistant accepts pasted educational text and creates a summary, key points and revision prompts. Check results against the original material.

## Images and graphs

Figures are converted to pencil sketches automatically during import. Expand Review extracted sketches to inspect them. Keep the corresponding FIGURE markers in the text to include the sketches. Scanned-page detection may miss figures or select noise. Review graphs and labels before exporting.

## Image preprocessing

The Image preprocessing dropdown applies to scanned PDF pages before OCR and figure detection. Choose None, Pillow for contrast enhancement, or OpenCV for deskewing and thresholding. OpenCV requires requirements-ocr.txt. Generated documents contain only pencil-style figure conversions. The original figure is not embedded in the output.
