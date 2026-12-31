/**
 * HirePath AI™ — Safe One-Way Sync: Cloudflare D1 -> Neon Postgres (Vercel Backup)
 *
 * Usage (from vercel_app/):
 *   $env:DATABASE_URL="postgresql://..." ; npm run sync:d1
 *
 * - READ-ONLY against Cloudflare D1 (never modifies or deletes D1 data).
 * - Uses ON CONFLICT DO NOTHING in Neon Postgres (safe to re-run anytime).
 * - Automatically resets SERIAL sequences after importing rows with explicit IDs.
 */
import { execFileSync } from "node:child_process";
import { resolve, dirname } from "node:path";
import { fileURLToPath } from "node:url";
import { neon } from "@neondatabase/serverless";

const __dirname = dirname(fileURLToPath(import.meta.url));
const CF_DIR = resolve(__dirname, "../../cf_worker");
const D1_DB_ID = "3b5e1b66-e6a6-4891-9dc0-f5a53c1d24c3";

const pgUrl = process.env.DATABASE_URL || process.env.POSTGRES_URL;
if (!pgUrl) {
  console.error("ERROR: Set DATABASE_URL (from Neon / Vercel) before running sync:d1.");
  process.exit(1);
}

const sql = neon(pgUrl);

function queryD1(tableSql) {
  const isWin = process.platform === "win32";
  const bin = isWin ? "npx.cmd" : "npx";
  const out = execFileSync(
    bin,
    ["cf", "d1", "query", D1_DB_ID, "--sql", tableSql],
    {
      cwd: CF_DIR,
      encoding: "utf8",
      shell: isWin,
      maxBuffer: 25 * 1024 * 1024,
    }
  );
  // Strip any leading CLI banner/warnings and parse JSON result
  const jsonStart = out.search(/[\[{]/);
  if (jsonStart === -1) return [];
  const parsed = JSON.parse(out.slice(jsonStart));
  // Support both array-of-batches and direct results shapes
  if (Array.isArray(parsed)) {
    return parsed[0]?.results ?? parsed;
  }
  return parsed?.results ?? parsed?.result?.[0]?.results ?? [];
}

async function syncTable(table, pkCol, hasSerialId = true) {
  process.stdout.write(`Reading ${table} from Cloudflare D1... `);
  let rows = [];
  try {
    rows = queryD1(`SELECT * FROM ${table}`);
  } catch (err) {
    console.log(`SKIPPED (${err.message.split("\n")[0]})`);
    return;
  }
  if (!Array.isArray(rows) || rows.length === 0) {
    console.log("0 rows.");
    return;
  }

  let inserted = 0;
  for (const row of rows) {
    const cols = Object.keys(row);
    const placeholders = cols.map((_, i) => `$${i + 1}`).join(", ");
    const values = cols.map((c) => row[c]);
    const colList = cols.map((c) => `"${c}"`).join(", ");
    const q = `INSERT INTO "${table}" (${colList}) VALUES (${placeholders}) ON CONFLICT ("${pkCol}") DO NOTHING`;
    await sql.query(q, values);
    inserted++;
  }

  if (hasSerialId) {
    await sql.query(
      `SELECT setval(pg_get_serial_sequence('"${table}"', 'id'), COALESCE((SELECT MAX(id) FROM "${table}"), 1), true)`
    );
  }
  console.log(`Synced ${inserted} row(s).`);
}

console.log("=== HirePath AI™ Sync: Cloudflare D1 -> Neon Postgres ===");
await syncTable("roles", "role_id", false);
await syncTable("users", "id", true);
await syncTable("user_drafts", "user_id", false);
await syncTable("user_outputs", "id", true);
await syncTable("portfolios", "id", true);
await syncTable("activity_logs", "id", true);
await syncTable("contact_messages", "id", true);
console.log("=== Sync complete! ===");
