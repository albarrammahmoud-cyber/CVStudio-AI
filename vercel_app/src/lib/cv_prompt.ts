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

MANDATORY ATS ACCURACY RULES:
1. STRICT REVERSE-CHRONOLOGICAL ORDER: Order "experience" and "education" strictly from NEWEST to OLDEST (current/Present roles FIRST).
2. ACCURATE YEARS OF EXPERIENCE: Always calculate total years of experience using the current year provided in the prompt (from earliest relevant start year to the current year). Never copy outdated counts blindly.
3. VALID LINKEDIN URL ONLY: Only populate "linkedin" if a complete profile URL with a real username slug after "/in/" exists. Otherwise return "".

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
  const currentYear = new Date().getFullYear();

  return `Current Year: ${currentYear}
Output Language: ${langLabel}
${target}${tone}
Source CV / Career Information:
---
${safeText}
---

Generate the ATS-optimized executive CV JSON now (experience & education strictly NEWEST -> OLDEST).`;
}

const MONTH_MAP: Record<string, number> = {
  jan: 1, feb: 2, mar: 3, apr: 4, may: 5, jun: 6,
  jul: 7, aug: 8, sep: 9, oct: 10, nov: 11, dec: 12,
  "يناير": 1, "فبراير": 2, "مارس": 3, "أبريل": 4, "ابريل": 4,
  "مايو": 5, "يونيو": 6, "يوليو": 7, "أغسطس": 8, "اغسطس": 8,
  "سبتمبر": 9, "أكتوبر": 10, "اكتوبر": 10, "نوفمبر": 11, "ديسمبر": 12,
};

function parsePeriodEndScore(period: string): number {
  const txt = (period || "").toLowerCase();
  if (/present|current|now|حتى الآن|حتي الان|الآن|الان|مستمر/.test(txt)) {
    return 999912;
  }
  const parts = txt.split(/[-–—toإلى]/);
  const tail = (parts[parts.length - 1] || txt).trim();
  const yrMatch = tail.match(/(19\d{2}|20\d{2})/) || txt.match(/(19\d{2}|20\d{2})/g)?.slice(-1);
  const yr = yrMatch ? parseInt(yrMatch[0], 10) : 0;
  let mo = 0;
  for (const [k, v] of Object.entries(MONTH_MAP)) {
    if (tail.includes(k)) { mo = v; break; }
  }
  return yr * 100 + mo;
}

export function sanitizeGeneratedCV(cv: Record<string, unknown>): Record<string, unknown> {
  // 1. Strip bare/incomplete LinkedIn URLs (e.g., "linkedin.com/in" without username slug)
  const li = String(cv.linkedin || "").trim();
  if (li) {
    const clean = li.replace(/^https?:\/\/(www\.)?/i, "").replace(/\/+$/, "");
    const low = clean.toLowerCase();
    if (
      low === "linkedin.com" ||
      low === "linkedin.com/in" ||
      low === "linkedin.com/pub" ||
      (low.includes("linkedin.com/in/") && clean.split(/\/in\//i)[1].trim().length < 2)
    ) {
      cv.linkedin = "";
    }
  }

  // 2. Sort experience strictly reverse-chronologically (Newest -> Oldest)
  if (Array.isArray(cv.experience) && cv.experience.length > 1) {
    cv.experience = [...cv.experience].sort(
      (a: Record<string, unknown>, b: Record<string, unknown>) =>
        parsePeriodEndScore(String(b.period || "")) - parsePeriodEndScore(String(a.period || ""))
    );
  }

  // 3. Sort education strictly reverse-chronologically (Newest -> Oldest)
  if (Array.isArray(cv.education) && cv.education.length > 1) {
    cv.education = [...cv.education].sort(
      (a: Record<string, unknown>, b: Record<string, unknown>) =>
        parsePeriodEndScore(String(b.year || "")) - parsePeriodEndScore(String(a.year || ""))
    );
  }

  return cv;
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
