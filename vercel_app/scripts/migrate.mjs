import { readFileSync } from "node:fs";
import { resolve, dirname } from "node:path";
import { fileURLToPath } from "node:url";
import { neon } from "@neondatabase/serverless";

const __dirname = dirname(fileURLToPath(import.meta.url));
const url = process.env.DATABASE_URL || process.env.POSTGRES_URL;

if (!url) {
  console.error("ERROR: Set DATABASE_URL or POSTGRES_URL before running migrate.");
  process.exit(1);
}

const sqlText = readFileSync(resolve(__dirname, "../migrations/0001_init.sql"), "utf8");
const statements = sqlText
  .split(/;\s*\n/)
  .map((s) => s.replace(/--.*$/gm, "").trim())
  .filter(Boolean);

const sql = neon(url);
for (let i = 0; i < statements.length; i++) {
  await sql.query(statements[i]);
  console.log(`[${i + 1}/${statements.length}] OK`);
}
console.log("Neon Postgres migration complete!");
