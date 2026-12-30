"""Document validation and text extraction for PDF, DOCX, TXT/MD, and Images (OCR)."""

from __future__ import annotations

import io
from pathlib import Path
from typing import Dict, Any

from app.config import settings


def validate_upload(filename: str, size_bytes: int) -> None:
    if not filename:
        raise ValueError("Uploaded file must have a valid filename.")
    ext = Path(filename).suffix.lower()
    if ext not in settings.ALLOWED_UPLOAD_EXTS:
        allowed = ", ".join(settings.ALLOWED_UPLOAD_EXTS)
        raise ValueError(f"Unsupported file type '{ext}'. Allowed types: {allowed}")
    max_bytes = settings.MAX_UPLOAD_MB * 1024 * 1024
    if size_bytes <= 0:
        raise ValueError("Uploaded file is empty.")
    if size_bytes > max_bytes:
        raise ValueError(f"File exceeds the {settings.MAX_UPLOAD_MB} MB upload limit.")


def extract_text_from_bytes(filename: str, content: bytes) -> Dict[str, Any]:
    """Extract readable text from supported document uploads."""
    validate_upload(filename, len(content))
    ext = Path(filename).suffix.lower()

    if ext in {".txt", ".md"}:
        text = content.decode("utf-8", errors="replace").strip()
        return {"text": text, "method": "utf8_text", "notes": "Extracted plain text directly."}

    if ext == ".pdf":
        # Prefer PyMuPDF (fitz), fallback to pypdf
        try:
            import fitz  # PyMuPDF

            doc = fitz.open(stream=content, filetype="pdf")
            pages = [page.get_text("text") for page in doc]
            doc.close()
            text = "\n".join(pages).strip()
            if text:
                return {"text": text, "method": "pymupdf", "notes": f"Extracted text from {len(pages)} PDF page(s)."}
            return {"text": "", "method": "pymupdf", "notes": "PDF appears to be scanned/image-only (no embedded text found)."}
        except ImportError:
            from pypdf import PdfReader

            reader = PdfReader(io.BytesIO(content))
            pages = [p.extract_text() or "" for p in reader.pages]
            text = "\n".join(pages).strip()
            return {"text": text, "method": "pypdf", "notes": f"Extracted text from {len(pages)} PDF page(s)."}

    if ext == ".docx":
        from docx import Document

        doc = Document(io.BytesIO(content))
        parts = [p.text for p in doc.paragraphs if p.text.strip()]
        for table in doc.tables:
            for row in table.rows:
                row_text = " | ".join(cell.text.strip() for cell in row.cells if cell.text.strip())
                if row_text:
                    parts.append(row_text)
        text = "\n".join(parts).strip()
        return {"text": text, "method": "python-docx", "notes": f"Extracted {len(parts)} paragraph/table block(s) from DOCX."}

    if ext in {".png", ".jpg", ".jpeg", ".webp"}:
        from PIL import Image

        img = Image.open(io.BytesIO(content))
        try:
            import pytesseract

            if settings.TESSERACT_CMD:
                pytesseract.pytesseract.tesseract_cmd = settings.TESSERACT_CMD
            text = pytesseract.image_to_string(img).strip()
            if not text:
                return {
                    "text": "",
                    "method": "pytesseract_ocr",
                    "notes": "Image opened successfully, but no readable text was detected by OCR.",
                }
            return {"text": text, "method": "pytesseract_ocr", "notes": "Extracted text from image via local Tesseract OCR."}
        except Exception as exc:
            return {
                "text": "",
                "method": "ocr_unavailable",
                "notes": f"Image validated ({img.size[0]}x{img.size[1]}), but local Tesseract OCR binary is not available ({str(exc)[:120]}). Install Tesseract and set TESSERACT_CMD in .env, or paste text directly.",
            }

    raise ValueError(f"Unsupported extension: {ext}")
