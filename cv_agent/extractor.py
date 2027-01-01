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
    def _ocr_pdf_pages_with_gemini(file_path: str, page_indices: List[int], max_pages: int = 10) -> dict:
        """
        Targeted Gemini Vision OCR for specific scanned/image-only PDF pages.
        Renders ONLY the requested pages (dpi=200 for sharp Arabic/English certificates)
        and returns a dict {page_idx: extracted_text}.
        """
        if not page_indices:
            return {}

        from cv_agent.llm_client import get_gemini_api_keys
        api_keys = get_gemini_api_keys()
        if not api_keys:
            return {}

        results: dict = {}
        try:
            import pymupdf
            from google import genai
            from google.genai import types

            doc = pymupdf.open(file_path)
            target_indices = [i for i in page_indices if 0 <= i < len(doc)][:max_pages]
            if not target_indices:
                doc.close()
                return {}

            rendered = []
            for idx in target_indices:
                try:
                    pix = doc[idx].get_pixmap(dpi=200)
                    img_bytes = pix.tobytes("jpeg")
                    rendered.append((idx, types.Part.from_bytes(data=img_bytes, mime_type="image/jpeg")))
                except Exception as page_err:
                    print(f"[DocumentExtractor] Vision render page {idx + 1} error: {page_err}")
            doc.close()

            if not rendered:
                return {}

            # OCR each scanned page cleanly so no certificate/date/score is merged or dropped
            for idx, img_part in rendered:
                prompt = (
                    f"Extract ALL readable text from this CV/certificate page image (Page {idx + 1}) verbatim.\n"
                    "Pay special attention to: full names, degree titles, exact majors/specializations, "
                    "graduation/approval dates (YYYY/MM/DD or month/year), universities/faculties, "
                    "grades/GPAs/percentages/fractions (e.g., 622/800, 77.75%), language test names & scores "
                    "(e.g., TOEFL / IELTS / score), certificate numbers, contact info, job titles, and dates.\n"
                    "Preserve both Arabic and English text accurately. "
                    "Return ONLY the extracted text without commentary or markdown fences."
                )
                page_text = ""
                for key_idx, active_key in enumerate(api_keys):
                    client = genai.Client(api_key=active_key, http_options=types.HttpOptions(timeout=35_000))
                    for model_name in (
                        "gemini-3.1-flash-lite",
                        "gemini-3.5-flash-lite",
                        "gemini-3.5-flash",
                        "gemini-2.5-pro",
                    ):
                        try:
                            resp = client.models.generate_content(
                                model=model_name,
                                contents=[prompt, img_part],
                            )
                            candidate = (resp.text or "").strip()
                            if candidate and len(candidate) >= 15:
                                page_text = candidate
                                print(
                                    f"[DocumentExtractor] Gemini Vision OCR page {idx + 1} succeeded "
                                    f"via key #{key_idx + 1} / {model_name} ({len(page_text)} chars)"
                                )
                                break
                        except Exception as ocr_err:
                            print(
                                f"[DocumentExtractor] Vision OCR p.{idx + 1} key #{key_idx + 1} / "
                                f"'{model_name}' failed: {str(ocr_err)[:120]}"
                            )
                            continue
                    if page_text:
                        break
                if page_text:
                    results[idx] = page_text
        except Exception as e:
            print(f"[DocumentExtractor] Gemini Vision OCR error: {e}")

        return results

    @staticmethod
    def _ocr_pdf_with_gemini(file_path: str, max_pages: int = 10) -> str:
        """
        Full-PDF Gemini Vision OCR helper (used when all pages are scanned/image-only).
        """
        try:
            import pymupdf
            doc = pymupdf.open(file_path)
            total = len(doc)
            doc.close()
        except Exception:
            return ""
        page_map = DocumentExtractor._ocr_pdf_pages_with_gemini(
            file_path, list(range(total)), max_pages=max_pages
        )
        return "\n\n".join(
            f"--- [Page {i + 1} - OCR] ---\n{page_map[i]}"
            for i in sorted(page_map.keys())
        )

    @classmethod
    def extract_from_pdf(cls, file_path: str) -> str:
        """
        Extract text from PDF file using a resilient PER-PAGE HYBRID strategy:
        1. Try pypdf per page (pure Python, immune to C-API PyMuPDF errors like unknown keyword 'Qq').
        2. For any page with missing/sparse text (< 40 chars), try PyMuPDF per page.
        3. For any page STILL missing/sparse text (e.g., scanned certificate images in a hybrid PDF!),
           run targeted Gemini Vision OCR (dpi=200) on those exact pages ONLY.
        4. Merge ALL pages in exact numerical order (Page 1, Page 2, ..., Page N) so zero data is lost.
        """
        MIN_NATIVE_CHARS = 40
        page_texts: dict = {}
        total_pages = 0

        # Strategy 1: pypdf per page
        try:
            from pypdf import PdfReader
            reader = PdfReader(file_path)
            total_pages = len(reader.pages)
            for idx, page in enumerate(reader.pages):
                try:
                    t = (page.extract_text() or "").strip()
                    if t:
                        page_texts[idx] = t
                except Exception as page_err:
                    print(f"[DocumentExtractor] pypdf page {idx + 1} error: {page_err}")
        except Exception as e:
            print(f"[DocumentExtractor] pypdf extraction notice: {e}, falling back to PyMuPDF...")

        # Strategy 2: PyMuPDF per page for any missing or sparse pages
        missing_for_mupdf = (
            list(range(total_pages))
            if total_pages == 0
            else [i for i in range(total_pages) if len(page_texts.get(i, "")) < MIN_NATIVE_CHARS]
        )
        if total_pages == 0 or missing_for_mupdf:
            try:
                import pymupdf
                doc = pymupdf.open(file_path)
                if total_pages == 0:
                    total_pages = len(doc)
                    missing_for_mupdf = list(range(total_pages))
                for idx in missing_for_mupdf:
                    if idx >= len(doc):
                        continue
                    try:
                        t = (doc[idx].get_text("text") or "").strip()
                        if len(t) > len(page_texts.get(idx, "")):
                            page_texts[idx] = t
                    except Exception as page_err:
                        print(f"[DocumentExtractor] PyMuPDF page {idx + 1} error: {page_err}")
                doc.close()
            except Exception as e:
                print(f"[DocumentExtractor] PyMuPDF fallback failed: {e}")

        # Strategy 3: Targeted Gemini Vision OCR ONLY for scanned/image-only pages (< 40 native chars)
        scanned_pages = [
            i for i in range(total_pages)
            if len(page_texts.get(i, "").strip()) < MIN_NATIVE_CHARS
        ]
        if scanned_pages:
            print(
                f"[DocumentExtractor] Hybrid PDF detected: {len(scanned_pages)}/{total_pages} "
                f"scanned page(s) {[p + 1 for p in scanned_pages]} -> running Gemini Vision OCR..."
            )
            ocr_map = cls._ocr_pdf_pages_with_gemini(file_path, scanned_pages, max_pages=10)
            for idx, ocr_text in ocr_map.items():
                if len(ocr_text.strip()) > len(page_texts.get(idx, "").strip()):
                    page_texts[idx] = f"[OCR]\n{ocr_text.strip()}"

        # Merge ALL pages in exact numerical order
        merged_sections = []
        for idx in range(total_pages):
            txt = (page_texts.get(idx) or "").strip()
            if txt:
                merged_sections.append(f"--- [Page {idx + 1}] ---\n{txt}")

        if merged_sections:
            return "\n\n".join(merged_sections)

        # If nothing extracted from any strategy
        raise ValueError(
            "ملف الـ PDF عبارة عن صور غير قابلة للقراءة آلياً أو تالف (Scanned PDF). "
            "يرجى رفع ملف PDF نصي قابل للنسخ أو ملف Word (.docx)."
        )


# Backward compatibility alias
DocxExtractor = DocumentExtractor
