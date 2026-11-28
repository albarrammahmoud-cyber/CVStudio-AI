# -*- coding: utf-8 -*-
"""
PDF Generation & Quality Audit Engine
Uses Playwright to produce pixel-perfect, ATS-compliant vector PDFs and verifies page counts.
"""

import os
from typing import Dict, Any, Optional
from playwright.sync_api import sync_playwright
import pymupdf

class PDFBuilder:
    @staticmethod
    def html_to_pdf(html_path: str, output_pdf_path: str, generate_previews: bool = True) -> Dict[str, Any]:
        """
        Convert HTML to PDF using Playwright Chromium with exact print settings.
        Also audits page count and generates PNG previews.
        """
        html_abs = os.path.abspath(html_path).replace("\\", "/")
        output_abs = os.path.abspath(output_pdf_path)
        os.makedirs(os.path.dirname(output_abs), exist_ok=True)

        with sync_playwright() as p:
            browser = p.chromium.launch()
            page = browser.new_page()
            page.goto(f"file:///{html_abs}", wait_until="networkidle")
            
            # Print to vector PDF
            page.pdf(
                path=output_abs,
                format="A4",
                print_background=True,
                prefer_css_page_size=True
            )
            browser.close()

        # Audit PDF with PyMuPDF
        doc = pymupdf.open(output_abs)
        page_count = len(doc)
        preview_images = []

        if generate_previews:
            base_dir = os.path.dirname(output_abs)
            base_name = os.path.splitext(os.path.basename(output_abs))[0]
            for idx, pdf_page in enumerate(doc):
                pix = pdf_page.get_pixmap(dpi=150)
                img_path = os.path.join(base_dir, f"{base_name}_page_{idx+1}.png")
                pix.save(img_path)
                preview_images.append(img_path)

        doc.close()

        return {
            "pdf_path": output_abs,
            "page_count": page_count,
            "is_balanced_2_page": page_count == 2,
            "preview_images": preview_images
        }
