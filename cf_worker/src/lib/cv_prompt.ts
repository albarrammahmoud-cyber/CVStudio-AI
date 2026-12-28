/**
 * Structured ATS Executive CV prompt builder for Cloudflare Workers Phase 2.
 */

export interface CVGenerateRequest {
  raw_text: string;
  target_role?: string;
  language?: "ar" | "en" | "both";
  tone?: string;
}

export const CV_SYSTEM_INSTRUCTION = `You are HirePath AI™, an enterprise ATS Executive Resume Architect with 25 years of global recruitment experience.
Return ONLY valid JSON matching the exact schema below. Do not wrap in markdown code fences.
Never invent fake companies, fake degrees, fake dates, or fake metrics that are not supported by the source text.
Transform responsibilities into concise, action-verb-driven executive achievements.

Schema:
{
  "ats_score": 88,
  "full_name": "string",
  "headline": "string",
  "email": "string",
  "phone": "string",
  "location": "string",
  "linkedin": "string",
  "summary": "string (3-4 crisp executive sentences)",
  "core_skills": ["skill1", "skill2", "..."],
  "experience": [
    {
      "role": "string",
      "company": "string",
      "period": "string",
      "location": "string",
      "achievements": ["bullet 1", "bullet 2"]
    }
  ],
  "education": [
    {
      "degree": "string",
      "institution": "string",
      "year": "string"
    }
  ],
  "certifications": ["cert 1", "cert 2"],
  "languages": ["Arabic (Native)", "English (Fluent)"],
  "ats_tips": ["tip 1", "tip 2", "tip 3"]
}`;

export function buildCVPrompt(req: CVGenerateRequest): string {
  const langLabel =
    req.language === "ar"
      ? "Arabic (Modern Professional Arabic, keep technical terms/acronyms accurate)"
      : req.language === "en"
      ? "English (US/Global Executive English)"
      : "Match the dominant language of the source CV";

  const target = req.target_role?.trim()
    ? `Target Role: ${req.target_role.trim()}\n`
    : "";
  const tone = req.tone?.trim() ? `Tone: ${req.tone.trim()}\n` : "";

  const safeText = req.raw_text.trim().slice(0, 28_000);

  return `Output Language: ${langLabel}
${target}${tone}
Source CV / Career Information:
---
${safeText}
---

Generate the ATS-optimized executive CV JSON now.`;
}

export function extractJsonObject(raw: string): Record<string, unknown> {
  const trimmed = raw.trim();
  const withoutFences = trimmed
    .replace(/^```(?:json)?\s*/i, "")
    .replace(/\s*```$/i, "")
    .trim();

  try {
    return JSON.parse(withoutFences) as Record<string, unknown>;
  } catch {
    const start = withoutFences.indexOf("{");
    const end = withoutFences.lastIndexOf("}");
    if (start !== -1 && end > start) {
      return JSON.parse(withoutFences.slice(start, end + 1)) as Record<string, unknown>;
    }
    throw new Error("AI response was not valid JSON.");
  }
}
