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
    def html_to_pdf(
        html_path: str,
        output_pdf_path: str,
        generate_previews: bool = True,
        strict_single_page: bool = False,
    ) -> Dict[str, Any]:
        """
        Convert HTML to PDF using Playwright Chromium with exact print settings.
        Also audits page count and generates PNG previews.
        When strict_single_page is True (or filename ends with '_1page.pdf'),
        automatically tightens print spacing and scales down until page_count == 1.
        """
        html_abs = os.path.abspath(html_path).replace("\\", "/")
        output_abs = os.path.abspath(output_pdf_path)
        os.makedirs(os.path.dirname(output_abs), exist_ok=True)
        enforce_one_page = strict_single_page or output_abs.lower().endswith("_1page.pdf")

        with sync_playwright() as p:
            try:
                browser = p.chromium.launch()
            except Exception:
                browser = p.chromium.launch(channel="msedge")
            page = browser.new_page()
            page.goto(f"file:///{html_abs}", wait_until="networkidle")

            # Initial render at 1.0 scale
            page.pdf(
                path=output_abs,
                format="A4",
                print_background=True,
                prefer_css_page_size=True,
            )

            if enforce_one_page:
                with pymupdf.open(output_abs) as chk:
                    pages = len(chk)
                if pages > 1:
                    # Step 1: Slightly tighten vertical margins/gaps while keeping clean A4 side margins
                    page.add_style_tag(content="""
                        @page { margin: 9mm 12mm !important; }
                        html, body { width: 100% !important; max-width: 100% !important; overflow-wrap: break-word !important; }
                        body { line-height: 1.28 !important; }
                        h1, h2, h3, .section, section, ul, li, p {
                            margin-top: 2px !important;
                            margin-bottom: 2px !important;
                        }
                    """)
                    # Step 2: Binary-search the largest scale (between 0.50 and 1.00) that fits 1 page
                    low, high = 0.50, 1.00
                    best_scale = 0.50
                    for _ in range(7):
                        mid = round((low + high) / 2.0, 3)
                        page.pdf(
                            path=output_abs,
                            format="A4",
                            print_background=True,
                            prefer_css_page_size=True,
                            scale=mid,
                        )
                        with pymupdf.open(output_abs) as chk:
                            pages = len(chk)
                        if pages <= 1:
                            best_scale = mid
                            low = mid
                        else:
                            high = mid
                    # Ensure final saved PDF uses the largest valid 1-page scale
                    page.pdf(
                        path=output_abs,
                        format="A4",
                        print_background=True,
                        prefer_css_page_size=True,
                        scale=best_scale,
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
