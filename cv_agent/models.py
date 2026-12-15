# -*- coding: utf-8 -*-
"""
Data Models for Structured ATS CVs
"""

from typing import List, Optional
from pydantic import BaseModel, Field

class PersonalInfo(BaseModel):
    full_name: str = Field(description="Full professional name")
    target_title: str = Field(description="Target professional title / headline")
    location: str = Field(description="City and Country only (include work arrangement or relocation ONLY if explicitly requested by the candidate)")
    phone_numbers: List[str] = Field(default_factory=list, description="Contact phone numbers")
    email: Optional[str] = Field(default=None, description="Professional email address if available")
    linkedin_url: Optional[str] = Field(default=None, description="LinkedIn profile URL")
    github_url: Optional[str] = Field(default=None, description="GitHub profile URL")
    portfolio_url: Optional[str] = Field(default=None, description="Personal website, Dev.to, or portfolio URL")

class CompetencyCategory(BaseModel):
    category_name: str = Field(description="Category name (e.g. Access Technologies, Network Management)")
    skills: List[str] = Field(description="List of skills or technologies in this category")

class ExperienceItem(BaseModel):
    job_title: str = Field(description="Official or target role title")
    company_name: str = Field(description="Employer / Company name")
    location: str = Field(description="Work location (city, country or regions)")
    start_date: str = Field(description="Role start date (Month Year or Year)")
    end_date: str = Field(description="Role end date or 'Present' / 'حتى الآن'")
    is_current: bool = Field(default=False, description="Whether this is the current active role")
    achievements: List[str] = Field(description="List of high-impact accomplishment bullets starting with strong action verbs")
    tools_used: Optional[str] = Field(default=None, description="Tools, software, and hardware platforms used in this role")

class ProjectItem(BaseModel):
    project_name: str = Field(description="Title of the project")
    role: str = Field(description="Candidate's role in the project (e.g. Project Owner & Lead)")
    context: str = Field(description="Context or product type (e.g. Live Production Web App)")
    bullets: List[str] = Field(description="Key contributions and technical architecture highlights")

class EducationItem(BaseModel):
    degree: str = Field(description="Degree name (e.g. Doctor of Business Administration, B.Sc.)")
    field_of_study: str = Field(description="Major / Specialization")
    institution: str = Field(description="University or institute name and faculty")
    graduation_date: str = Field(description="Graduation date or expected completion")
    honors_or_grade: Optional[str] = Field(default=None, description="Honors or GPA / Grade if provided")

class CertificationItem(BaseModel):
    name: str = Field(description="Certification or credential name (e.g. CCNA)")
    issuing_organization: str = Field(description="Issuing entity (e.g. Cisco Systems)")
    year: str = Field(description="Year acquired or validity")
    status: Optional[str] = Field(default="Active", description="Status (Active, Valid, etc.)")

class ExecutiveHighlight(BaseModel):
    title: str = Field(description="Highlight title (e.g. Crisis & Outage Mastery)")
    description: str = Field(description="Concise description demonstrating executive / strategic value")

class LanguageItem(BaseModel):
    language: str = Field(description="Language name (e.g. Arabic / English)")
    proficiency: str = Field(description="Proficiency level (e.g. Native / Professional)")

class CVData(BaseModel):
    personal_info: PersonalInfo
    summary: str = Field(description="Executive career summary (3-5 compelling sentences)")
    competencies: List[CompetencyCategory] = Field(description="Categorized technical & professional competencies ordered by relevance to target specialty first")
    work_experience: List[ExperienceItem] = Field(description="Work experiences ordered by relevance to target specialty and career field first (core domain roles before volunteer/unrelated roles), using recency as tie-breaker")
    projects: List[ProjectItem] = Field(default_factory=list, description="Key projects and digital initiatives ordered by relevance to target specialty first")
    education: List[EducationItem] = Field(description="Educational background and degrees ordered by relevance to target specialty and degree level first")
    certifications: List[CertificationItem] = Field(default_factory=list, description="Professional certifications ordered by relevance to target specialty first")
    executive_highlights: List[ExecutiveHighlight] = Field(default_factory=list, description="Core leadership value propositions")
    languages: List[LanguageItem] = Field(description="Languages and proficiency levels")
