import pymupdf
from pptx import  Presentation

def extract_pdf_text(uploaded_file):
    pdf_bytes = uploaded_file.getvalue()

    with pymupdf.open(
        stream=pdf_bytes,
        filetype="pdf"
    ) as document:

        text = ""

        for page in document:
            text += page.get_text() + "\n"

    return text

def extract_pptx_text(uploaded_file):
    presentation = Presentation(uploaded_file)

    text = ""

    for index, slide in enumerate(presentation.slides, start=1):

        text += f"\n--- Silde {index} ---\n"

        for shape in slide.shapes:
            if shape.has_text_frame:
                text += shape.text + "\n"

    return text

def extract_txt_text(uploaded_file):
    return uploaded_file.getvalue().decode("utf-8-sig")

def extract_text(uploaded_file):
    filename = uploaded_file.name.lower()

    if filename.endswith(".pdf"):
        return extract_pdf_text(uploaded_file)

    elif filename.endswith(".pptx"):
        return extract_pptx_text(uploaded_file)

    elif filename.endswith(".txt"):
        return extract_txt_text(uploaded_file)

    else:
        raise ValueError("Unsupported file type.")