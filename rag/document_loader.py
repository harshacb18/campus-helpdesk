from pathlib import Path
from pypdf import PdfReader


def load_pdf(path: str | Path) -> tuple[list[dict], int]:
    path = Path(path)
    reader = PdfReader(str(path))
    pages = []
    for page_number, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""
        if text.strip():
            pages.append({
                "text": text,
                "page_number": page_number,
                "filename": path.name,
                "document_id": path.stem,
            })
    return pages, len(reader.pages)
