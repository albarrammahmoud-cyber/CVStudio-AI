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
    def _last_page_fill_ratio(pdf_path: str) -> float:
        """
        Estimate how vertically filled the last page of a PDF is (0.0 to 1.0).
        Uses the lowest y-coordinate of any text block or drawing on the last page.
        """
        try:
            with pymupdf.open(pdf_path) as doc:
                if len(doc) == 0:
                    return 0.0
                last_page = doc[-1]
                page_h = float(last_page.rect.height or 1.0)
                max_y = 0.0
                for b in last_page.get_text("blocks"):
                    if len(b) >= 5 and str(b[4]).strip():
                        if float(b[3]) > max_y:
                            max_y = float(b[3])
                return max(0.0, min(1.0, max_y / page_h))
        except Exception:
            return 1.0

    @staticmethod
    def html_to_pdf(
        html_path: str,
        output_pdf_path: str,
        generate_previews: bool = True,
        strict_single_page: bool = False,
        auto_fit_orphan_threshold: float = 0.30,
    ) -> Dict[str, Any]:
        """
        Convert HTML to PDF using Playwright Chromium with exact print settings.
        Also audits page count and generates PNG previews.
        - When strict_single_page is True (or filename ends with '_1page.pdf'),
          tightens print spacing and binary-searches the largest scale that fits 1 page.
        - For normal CVs (strict_single_page=False), automatically detects slight 1-page
          overflow (e.g., page 2 has <= 30% vertical fill, like a trailing Languages or
          Education block) and smartly compacts it onto 1 crisp A4 page!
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

            with pymupdf.open(output_abs) as chk:
                pages = len(chk)

            # Detect slight overflow on normal 2-page PDFs (orphan tail <= 30% of page 2)
            should_compact = enforce_one_page and pages > 1
            min_scale = 0.50
            if not should_compact and pages == 2:
                fill_ratio = PDFBuilder._last_page_fill_ratio(output_abs)
                if fill_ratio <= auto_fit_orphan_threshold:
                    should_compact = True
                    min_scale = 0.78  # Keep normal CV crisp & highly readable
                    print(
                        f"[PDFBuilder] Smart Auto-Fit: page 2 only {fill_ratio*100:.1f}% full "
                        f"for {os.path.basename(output_abs)} -> fitting onto 1 crisp page."
                    )

            if should_compact:
                # Step 1: Slightly tighten vertical margins/gaps while keeping clean A4 side margins
                page.add_style_tag(content="""
                    @page { margin: 8.5mm 12mm !important; }
                    html, body { width: 100% !important; max-width: 100% !important; overflow-wrap: break-word !important; }
                    body { line-height: 1.24 !important; }
                    h1, h2, h3, .section, section, ul, li, p {
                        margin-top: 2px !important;
                        margin-bottom: 2px !important;
                    }
                    .section-title { margin-top: 6px !important; margin-bottom: 3px !important; }
                """)
                # First try scale=1.0 with tightened CSS before scaling down at all
                page.pdf(
                    path=output_abs,
                    format="A4",
                    print_background=True,
                    prefer_css_page_size=True,
                    scale=1.0,
                )
                with pymupdf.open(output_abs) as chk:
                    pages = len(chk)

                if pages > 1:
                    # Step 2: Binary-search the largest scale that fits 1 page
                    low, high = min_scale, 1.00
                    best_scale = min_scale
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
