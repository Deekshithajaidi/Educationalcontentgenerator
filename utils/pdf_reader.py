from pypdf import PdfReader


def extract_text_from_pdf(pdf_path):
    """
    Extracts text from a PDF file and returns it as a single string.
    """
    reader = PdfReader(pdf_path)
    text = ""

    for page in reader.pages:
        page_text = page.extract_text()
        if page_text:
            text += page_text + "\n"

    return text
