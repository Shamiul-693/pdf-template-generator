import fitz
from pathlib import Path


def extract_text_from_pdf(pdf_path: str) -> str:
    pdf_file = Path(pdf_path)

    if not pdf_file.exists():
        raise FileNotFoundError(f"PDF not found: {pdf_path}")

    document = fitz.open(pdf_file)

    all_pages_text = []

    for page_number, page in enumerate(document, start=1):
        page_text = page.get_text()
        all_pages_text.append(f"\n\n--- PAGE {page_number} ---\n\n{page_text}")

    document.close()

    return "\n".join(all_pages_text)