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
    def extract_from_pdf(file_path: str) -> str:
        """
        Extract text from PDF file using a resilient multi-tier strategy:
        1. Primary: pypdf (pure Python, immune to C-API PyMuPDF syntax errors like unknown keyword 'Qq')
        2. Fallback: PyMuPDF / fitz with per-page safety guards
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

        # If nothing extracted
        if not text_lines:
            raise ValueError("Could not extract any readable text from the provided PDF file. The file may be image-only or corrupted.")

        return "\n\n".join(text_lines)


# Backward compatibility alias
DocxExtractor = DocumentExtractor
