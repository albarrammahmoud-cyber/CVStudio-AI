# -*- coding: utf-8 -*-
"""
HTML Template Renderer for ATS Resumes
"""

import os
from typing import Optional
from jinja2 import Environment, FileSystemLoader
from cv_agent.models import CVData

class ResumeRenderer:
    def __init__(self, templates_dir: Optional[str] = None):
        if templates_dir is None:
            templates_dir = os.path.join(os.path.dirname(__file__), "templates")
        self.env = Environment(loader=FileSystemLoader(templates_dir))

    def render(self, cv: CVData, language: str = "en", layout: str = "2page") -> str:
        """
        Render CVData to HTML string (supports '2page' or '1page' layout)
        """
        is_ar = language.lower() in ["ar", "arabic"]
        if layout == "1page":
            template_name = "template_ar_1page.html.j2" if is_ar else "template_en_1page.html.j2"
        else:
            template_name = "template_ar.html.j2" if is_ar else "template_en.html.j2"

        template = self.env.get_template(template_name)
        return template.render(cv=cv)

    def render_to_file(self, cv: CVData, output_path: str, language: str = "en", layout: str = "2page") -> str:
        """
        Render CVData to an HTML file
        """
        html_content = self.render(cv, language=language, layout=layout)
        os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(html_content)
        return output_path
