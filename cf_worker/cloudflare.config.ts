import { defineConfig, bindings } from "cf/config";
import * as entrypoint from "./src/index.ts" with { type: "cf-worker" };

export default defineConfig(({ mode }) => ({
  worker: {
    name: mode === "staging" ? "hirepath-ai-staging" : "hirepath-ai",
    entrypoint,
    compatibilityDate: "2026-12-28",
    observability: {
      enabled: true,
      traces: {
        enabled: true,
      },
    },
    bindings: {
      // Replace with your real D1 Database ID after running: cf d1 create hirepath-ai-db
      DB: bindings.d1({
        databaseId: "REPLACE_WITH_YOUR_D1_DATABASE_ID",
      }),
      // Replace with your real R2 bucket name after running: cf r2 bucket create hirepath-ai-uploads
      UPLOADS: bindings.r2({
        bucketName: "hirepath-ai-uploads",
      }),
    },
  },
}));
