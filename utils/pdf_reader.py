from pypdf import PdfReader
from utils.ocr_reader import extract_text_from_scanned_pdf


def extract_text_from_pdf(pdf_path):
    reader = PdfReader(pdf_path)
    text = ""

    for page in reader.pages:
        page_text = page.extract_text()
        if page_text:
            text += page_text + "\n"

    if not text.strip():
        print("Scanned PDF detected. Running OCR...")
        text = extract_text_from_scanned_pdf(pdf_path)

    return text

