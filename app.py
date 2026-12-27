import streamlit as st
from pathlib import Path
from base64 import b64encode
from inkify.models import Settings
from inkify.fonts import catalog, load_font
from inkify.handwriting import render_notes
from inkify.exports import image_bytes, pdf_bytes, zip_bytes, word_bytes, jpeg_archive
from inkify.study_assistant import study_notes
from inkify import custom_styles as profiles
from PIL import Image, ImageDraw

st.set_page_config(page_title="Inkify AI", page_icon="📝", layout="wide")
# The bundled illustration is embedded so the header works without network access.
hero = b64encode((Path(__file__).parent / "assets" / "inkify-hero.svg").read_bytes()).decode()
st.markdown(f"""
<div role="banner" style="background:#142643 url('data:image/svg+xml;base64,{hero}') center right / cover no-repeat;
    border-radius:18px; min-height:190px; padding:30px 26px; display:flex; flex-direction:column;
    justify-content:center; color:#fffdf1; box-sizing:border-box;">
    <div style="font-size:clamp(30px,5vw,52px);font-weight:750;line-height:1.1;max-width:58%;">Inkify AI</div>
    <div style="font-size:clamp(13px,2vw,19px);margin-top:12px;max-width:57%;color:#e2edf5;">Turn PDF and Word documents into handwritten-style notes.</div>
</div>
""", unsafe_allow_html=True)


with st.sidebar:
    st.header("Handwriting settings")
    font = st.selectbox("Handwriting style", list(catalog()), help="Choose a bundled, licensed handwriting font.")
    preview = Image.new("RGB", (380, 70), "#FFFEF7")
    ImageDraw.Draw(preview).text((8, 8), "The quick brown fox", font=load_font(font, 30), fill="#24468A")
    st.image(preview)
    ink = st.selectbox("Ink color", ["Blue","Black","Red","Dark navy","Purple","Green"], help="Choose the ink color.")
    colors = dict(zip(["Blue","Black","Red","Dark navy","Purple","Green"], ["#24468A","#191919","#A62B35","#172345","#69399A","#237248"]))
    paper = st.selectbox("Paper style", ["Ruled","Plain","Grid","Dotted","Margin"], help="Choose a notebook background.")
    size = st.selectbox("Paper size", ["A4","Letter"], help="Set the exported page dimensions.")
    bg = st.color_picker("Paper color", "#FFFEF7", help="Choose the paper background color.")
    font_size = st.slider("Font size", 16, 48, 32, help="Letter height in pixels.")
    spacing = st.slider("Line spacing", font_size+8, 85, max(42, font_size+8), help="Distance between baselines.")
    char = st.slider("Character spacing", 0.0, 4.0, 0.0, 0.5, help="Extra space between letters.")
    word = st.slider("Word spacing", 0.0, 15.0, 5.0, help="Extra space between words.")
    margin = st.slider("Margin width", 50, 180, 90, help="Page margins in pixels.")
    align = st.selectbox("Alignment", ["Left","Center","Right"], help="Align paragraph text.")
    variation = st.slider("Variation intensity", 0.0, 2.0, 0.5, help="Control subtle seeded letter movement.")
    numbers = st.checkbox("Page numbers", True, help="Print a number on each page.")
    structured = st.checkbox("Structured document layout", True, help="Format headings and questions with spacing and indentation.")
    with st.expander("Compare handwriting styles"):
        for name in catalog():
            sample = Image.new("RGB", (380, 60), "#FFFEF7")
            ImageDraw.Draw(sample).text((8, 5), "The quick brown fox", font=load_font(name, 28), fill="#24468A")
            st.image(sample, caption=name)

st.subheader("1. Import a document")
upload = st.file_uploader("PDF or Word document", type=["pdf","docx"], help="Upload a PDF or DOCX up to 15 MB. Scanned PDFs can use local OCR.")
preprocessing = st.selectbox("Image preprocessing", ["None", "Pillow", "OpenCV"],
    help="For scanned PDFs, Pillow improves contrast. OpenCV also attempts deskewing and thresholding. OpenCV requires requirements-ocr.txt.")
if upload and st.button("Import document"):
    try:
        data = upload.getvalue()
        if len(data) > 15*1024*1024:
            raise ValueError("Document must be at most 15 MB.")
        with st.spinner("Extracting text and figures..."):
            from inkify.document_figures import extract_figures
            text, figures = extract_figures(data, "DOCX" if upload.name.lower().endswith(".docx") else "PDF",
                                           preprocessing=preprocessing)
        st.session_state["document_text"] = text
        st.session_state["figures"] = figures
        st.session_state["document_name"] = Path(upload.name).stem
        st.session_state.pop("pages", None)
        st.success(f"Document imported with {len(figures)} figure(s). Review the text below.")
    except Exception as exc:
        st.error("Import failed. " + str(exc))

if "document_text" in st.session_state:
    st.subheader("2. Review and generate")
    title = st.text_input("Document title", value=st.session_state.get("document_name", ""), help="Heading placed at the start of the notebook.")
    body = st.text_area("Extracted document text", key="document_text", height=240, help="Correct OCR errors and formatting before generating.")
    figures = st.session_state.get("figures", {})
    if figures:
        with st.expander("Review extracted sketches"):
            st.caption("Keep figure markers in the text to include these sketches. Remove a marker to omit its figure.")
            for key, figure in figures.items():
                st.image(figure, caption="[[FIGURE:" + key + "]]", width=300)
    if st.button("Generate handwritten notes", type="primary"):
        settings = Settings(font=font, font_size=font_size, char_spacing=char, word_spacing=word,
            line_spacing=spacing, ink=colors[ink], paper=paper, size=size, background=bg,
            margin=margin, alignment=align, variation=variation, page_numbers=numbers)
        try:
            with st.spinner("Rendering notebook pages..."):
                st.session_state["pages"] = render_notes(body, settings, title, structured=structured, figures=figures)
                st.session_state["render_size"] = size
        except ValueError as exc:
            st.error(str(exc))

if "pages" in st.session_state:
    pages = st.session_state["pages"]
    st.subheader("3. Preview and export")
    index = st.selectbox("Preview page", list(range(len(pages))), format_func=lambda i: f"Page {i+1}", help="Choose a generated page.")
    st.image(pages[index], width="stretch")
    a,b,c = st.columns(3)
    a.download_button("Download PDF", pdf_bytes(pages, st.session_state["render_size"]), "inkify-notes.pdf", "application/pdf")
    b.download_button("Download Word", word_bytes(pages, st.session_state["render_size"]), "inkify-notes.docx", "application/vnd.openxmlformats-officedocument.wordprocessingml.document")
    c.download_button("Download JPEG page", image_bytes(pages[index], "JPEG"), f"inkify-page-{index+1}.jpg", "image/jpeg")
    if len(pages) > 1:
        st.download_button("Download all JPEG pages (ZIP)", jpeg_archive(pages), "inkify-jpegs.zip", "application/zip")
    st.caption("PDF and Word include all pages. Word contains page images to preserve handwriting appearance.")

st.divider()
st.subheader("Study assistant")
study = st.text_area("Study material", height=180, help="Paste educational text to summarize.")
if st.button("Create study notes"):
    try:
        st.session_state["study_result"] = study_notes(study)
    except ValueError as exc:
        st.error(str(exc))
if "study_result" in st.session_state:
    for heading, content in st.session_state["study_result"].items():
        st.markdown("**" + heading + "**")
        st.text(content)
    st.download_button("Download study notes", "\n\n".join(k+"\n"+v for k,v in st.session_state["study_result"].items()), "study-notes.txt", "text/plain")
