/**
 * Zero-dependency Gemini REST API client for Cloudflare Workers.
 * Mirrors the Python multi-key rotation and fallback chain in cv_agent/llm_client.py.
 */

export interface GeminiEnv {
  GEMINI_API_KEY?: string;
  GOOGLE_API_KEY?: string;
  GEMINI_API_KEY_2?: string;
  GEMINI_API_KEY_3?: string;
  GEMINI_API_KEYS?: string;
}

export const FALLBACK_MODELS = [
  "gemini-3.8-flash",
  "gemini-3.5-flash",
  "gemini-3.5-flash-lite",
  "gemini-3.1-flash-lite",
  "gemini-2.5-pro",
];

export function getGeminiApiKeys(env: GeminiEnv, primaryKey?: string): string[] {
  const raw: string[] = [];
  if (primaryKey) raw.push(primaryKey);
  if (env.GEMINI_API_KEY) raw.push(env.GEMINI_API_KEY);
  if (env.GOOGLE_API_KEY) raw.push(env.GOOGLE_API_KEY);
  if (env.GEMINI_API_KEY_2) raw.push(env.GEMINI_API_KEY_2);
  if (env.GEMINI_API_KEY_3) raw.push(env.GEMINI_API_KEY_3);
  if (env.GEMINI_API_KEYS) {
    raw.push(...env.GEMINI_API_KEYS.split(","));
  }

  const seen = new Set<string>();
  const out: string[] = [];
  for (const k of raw) {
    const clean = k.trim();
    if (clean && !seen.has(clean)) {
      seen.add(clean);
      out.push(clean);
    }
  }
  return out;
}

export interface GeminiCallOptions {
  prompt: string;
  systemInstruction?: string;
  model?: string;
  jsonMode?: boolean;
  apiKey?: string;
}

export async function generateWithGemini(
  env: GeminiEnv,
  opts: GeminiCallOptions
): Promise<{ text: string; modelUsed: string }> {
  const keys = getGeminiApiKeys(env, opts.apiKey);
  if (keys.length === 0) {
    throw new Error("No Gemini API key configured. Set GEMINI_API_KEY in Worker secrets.");
  }

  const models = opts.model
    ? [opts.model, ...FALLBACK_MODELS.filter((m) => m !== opts.model)]
    : FALLBACK_MODELS;

  const body: Record<string, unknown> = {
    contents: [{ role: "user", parts: [{ text: opts.prompt }] }],
  };
  if (opts.systemInstruction) {
    body.systemInstruction = { parts: [{ text: opts.systemInstruction }] };
  }
  if (opts.jsonMode) {
    body.generationConfig = { responseMimeType: "application/json" };
  }

  let lastError = "Gemini request failed";

  for (const key of keys) {
    for (const model of models) {
      const url = `https://generativelanguage.googleapis.com/v1beta/models/${encodeURIComponent(
        model
      )}:generateContent?key=${encodeURIComponent(key)}`;

      const res = await fetch(url, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(body),
      });

      if (res.ok) {
        const data = (await res.json()) as {
          candidates?: Array<{ content?: { parts?: Array<{ text?: string }> } }>;
        };
        const text =
          data.candidates?.[0]?.content?.parts
            ?.map((p) => p.text ?? "")
            .join("") ?? "";
        return { text, modelUsed: model };
      }

      const errText = await res.text();
      lastError = `${model} returned HTTP ${res.status}: ${errText.slice(0, 200)}`;

      // Retryable model/quota errors -> try next model or key
      if ([404, 429, 503, 504].includes(res.status)) {
        continue;
      }
      // Auth or non-retryable key error -> move directly to next key
      break;
    }
  }

  throw new Error(lastError);
}

export interface GeminiVisionOptions {
  prompt: string;
  imageBase64: string;
  mimeType?: string;
}

const VISION_MODELS = [
  "gemini-3.1-flash-lite",
  "gemini-3.5-flash-lite",
  "gemini-3.5-flash",
  "gemini-2.5-pro",
];

export async function generateWithGeminiVision(
  env: GeminiEnv,
  opts: GeminiVisionOptions
): Promise<{ text: string; modelUsed: string }> {
  const keys = getGeminiApiKeys(env);
  if (keys.length === 0) {
    throw new Error("No Gemini API key configured. Set GEMINI_API_KEY in environment secrets.");
  }

  const mimeType = opts.mimeType || "image/jpeg";
  const body = {
    contents: [
      {
        role: "user",
        parts: [
          { text: opts.prompt },
          { inlineData: { mimeType, data: opts.imageBase64 } },
        ],
      },
    ],
  };

  let lastError = "Gemini Vision OCR request failed";
  for (const key of keys) {
    for (const model of VISION_MODELS) {
      const url = `https://generativelanguage.googleapis.com/v1beta/models/${encodeURIComponent(
        model
      )}:generateContent?key=${encodeURIComponent(key)}`;

      const res = await fetch(url, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(body),
      });

      if (res.ok) {
        const data = (await res.json()) as {
          candidates?: Array<{ content?: { parts?: Array<{ text?: string }> } }>;
        };
        const text =
          data.candidates?.[0]?.content?.parts
            ?.map((p) => p.text ?? "")
            .join("") ?? "";
        return { text, modelUsed: model };
      }

      const errText = await res.text();
      lastError = `${model} returned HTTP ${res.status}: ${errText.slice(0, 200)}`;
      if ([404, 429, 503, 504].includes(res.status)) continue;
      break;
    }
  }

  throw new Error(lastError);
}
