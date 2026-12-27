import { defineConfig, bindings } from "cf/config";
import * as entrypoint from "./src/index.ts" with { type: "cf-worker" };

export default defineConfig(({ mode }) => ({
  accountId: "33e0b84c99e648362401aa90ff05fe55",
  worker: {
    name: mode === "staging" ? "hirepath-ai-staging" : "hirepath-ai",
    entrypoint,
    compatibilityDate: "2026-12-27",
    observability: {
      enabled: true,
      traces: {
        enabled: true,
      },
    },
    env: {
      DB: bindings.d1({
        id: "3b5e1b66-e6a6-4891-9dc0-f5a53c1d24c3",
        name: "hirepath-ai-db",
      }),
      // R2 can be added later once enabled in Cloudflare Dashboard (requires no code change to auth/D1).
    },
  },
}));
