# -*- coding: utf-8 -*-
"""
Multi-Format Document Extractor
Extracts clean, comprehensive text from .docx, .doc, and .pdf files.
Preserves paragraphs, tables, lists, and layout structure for AI processing.
"""

import os
from typing import List
from docx import Document
import pymupdf


class DocumentExtractor:
    @classmethod
    def extract_text(cls, file_path: str) -> str:
        """
        Extract text from supported document types (.docx, .pdf)
        """
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")

        ext = os.path.splitext(file_path)[1].lower()
        if ext in [".docx", ".doc"]:
            return cls.extract_from_docx(file_path)
        elif ext == ".pdf":
            return cls.extract_from_pdf(file_path)
        else:
            raise ValueError(f"Unsupported file format: {ext}. Please provide a .docx or .pdf file.")

    @staticmethod
    def extract_from_docx(file_path: str) -> str:
        """
        Extract text from Word document (paragraphs and tables)
        """
        doc = Document(file_path)
        content_lines: List[str] = []

        # 1. Paragraphs
        for para in doc.paragraphs:
            text = para.text.strip()
            if text:
                content_lines.append(text)

        # 2. Tables
        for table in doc.tables:
            for row in table.rows:
                row_cells = [cell.text.strip() for cell in row.cells if cell.text.strip()]
                if row_cells:
                    content_lines.append(" | ".join(row_cells))

        return "\n".join(content_lines)

    @staticmethod
    def _ocr_pdf_with_gemini(file_path: str, max_pages: int = 6) -> str:
        """
        Tier 3 fallback for scanned/image-only PDFs using Gemini Vision OCR.
        Renders up to max_pages pages to JPEG and extracts exact verbatim text.
        """
        from cv_agent.llm_client import get_gemini_api_keys
        api_keys = get_gemini_api_keys()
        if not api_keys:
            return ""

        try:
            import pymupdf
            from google import genai
            from google.genai import types

            doc = pymupdf.open(file_path)
            image_parts = []
            pages_to_scan = min(len(doc), max_pages)
            for idx in range(pages_to_scan):
                try:
                    pix = doc[idx].get_pixmap(dpi=150)
                    img_bytes = pix.tobytes("jpeg")
                    image_parts.append(types.Part.from_bytes(data=img_bytes, mime_type="image/jpeg"))
                except Exception as page_err:
                    print(f"[DocumentExtractor] Vision render page {idx} error: {page_err}")
            doc.close()

            if not image_parts:
                return ""

            prompt = (
                "Extract ALL readable text from these CV/resume page images verbatim, preserving "
                "headings, dates, numbers, contact info, bullets, Arabic and English text. "
                "Return ONLY the extracted text without commentary or markdown fences."
            )
            for key_idx, active_key in enumerate(api_keys):
                client = genai.Client(api_key=active_key, http_options=types.HttpOptions(timeout=30_000))
                for model_name in ("gemini-3.1-flash-lite", "gemini-3.5-flash-lite", "gemini-3.5-flash", "gemini-2.5-pro"):
                    try:
                        resp = client.models.generate_content(
                            model=model_name,
                            contents=[prompt, *image_parts],
                        )
                        text = (resp.text or "").strip()
                        if text and len(text) >= 40:
                            print(f"[DocumentExtractor] Gemini Vision OCR succeeded via key #{key_idx + 1} / {model_name} ({len(text)} chars, {pages_to_scan} pages)")
                            return text
                    except Exception as ocr_err:
                        print(f"[DocumentExtractor] Vision OCR key #{key_idx + 1} / '{model_name}' failed: {str(ocr_err)[:120]}")
                        continue
        except Exception as e:
            print(f"[DocumentExtractor] Gemini Vision OCR fallback error: {e}")

        return ""

    @classmethod
    def extract_from_pdf(cls, file_path: str) -> str:
        """
        Extract text from PDF file using a resilient multi-tier strategy:
        1. Primary: pypdf (pure Python, immune to C-API PyMuPDF syntax errors like unknown keyword 'Qq')
        2. Fallback: PyMuPDF / fitz with per-page safety guards
        3. OCR Fallback: Gemini Vision for scanned / image-only PDFs (up to 6 pages)
        """
        text_lines: List[str] = []

        # Strategy 1: pypdf (Rock-solid pure Python parser)
        try:
            from pypdf import PdfReader
            reader = PdfReader(file_path)
            for idx, page in enumerate(reader.pages):
                page_text = page.extract_text() or ""
                page_text = page_text.strip()
                if page_text:
                    text_lines.append(f"--- [Page {idx + 1}] ---\n{page_text}")
            if text_lines:
                return "\n\n".join(text_lines)
        except Exception as e:
            print(f"[DocumentExtractor] pypdf extraction notice: {e}, falling back to PyMuPDF...")

        # Strategy 2: PyMuPDF (as fallback)
        try:
            import pymupdf
            doc = pymupdf.open(file_path)
            for idx, page in enumerate(doc):
                try:
                    page_text = page.get_text("text").strip()
                    if page_text:
                        text_lines.append(f"--- [Page {idx + 1}] ---\n{page_text}")
                except Exception as page_err:
                    print(f"[DocumentExtractor] PyMuPDF page {idx} error: {page_err}")
            doc.close()
            if text_lines:
                return "\n\n".join(text_lines)
        except Exception as e:
            print(f"[DocumentExtractor] PyMuPDF fallback failed: {e}")

        # Strategy 3: Gemini Vision OCR for scanned / image-only PDFs
        ocr_text = cls._ocr_pdf_with_gemini(file_path)
        if ocr_text:
            return ocr_text

        # If nothing extracted
        raise ValueError(
            "ملف الـ PDF عبارة عن صور غير قابلة للقراءة آلياً أو تالف (Scanned PDF). "
            "يرجى رفع ملف PDF نصي قابل للنسخ أو ملف Word (.docx)."
        )


# Backward compatibility alias
DocxExtractor = DocumentExtractor
