import io
import pymupdf as fitz

from pptx import Presentation
from document_processor import extract_text

class MockUploadedFile(io.BytesIO):

    def __init__(self, content, filename, mime_type):

        super().__init__(content)

        self.name = filename
        self.type = mime_type
        self.size = len(content)

def test_extract_txt():

    content = "DNA stores genetic information.\n细胞核包含遗传物质。"

    uploaded_file = MockUploadedFile(
        content.encode("utf-8"),
        "biology.txt",
        "text/plain"
    )

    result = extract_text(uploaded_file)

    assert "DNA stores genetic information." in result

    assert "细胞核包含遗传物质。" in result

def test_extract_pdf():

    with fitz.open() as document:

        page = document.new_page()

        page.insert_text(
            (72, 72),
            "Biology 102 - Introduction to DNA"
        )

        page.insert_text(
            (72, 100),
            "DNA is a double-stranded molecule."
        )

        pdf_bytes = document.tobytes()

    uploaded_file = MockUploadedFile(
        pdf_bytes,
        "biology.pdf",
        "application/pdf"
    )

    result = extract_text(uploaded_file)

    assert "Biology 102" in result
    assert "Introduction to DNA" in result
    assert "double-stranded molecule" in result

def test_extract_pptx():

    presentation = Presentation()

    slide = presentation.slides.add_slide(
        presentation.slide_layouts[1]
    )

    slide.shapes.title.text = "Cell Biology"

    slide.placeholders[1].text = (
        "Mitochondria produce ATP."
    )

    buffer = io.BytesIO()

    presentation.save(buffer)

    uploaded_file = MockUploadedFile(
        buffer.getvalue(),
        "biology.pptx",
        "application/vnd.openxmlformats-officedocument.presentationml.presentation"
    )

    result = extract_text(uploaded_file)

    assert "Cell Biology" in result
    assert "Mitochondria produce ATP." in result