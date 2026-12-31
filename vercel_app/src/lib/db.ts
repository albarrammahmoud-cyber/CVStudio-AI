/**
 * Lazy-initialized Neon Postgres adapter with a D1-compatible API.
 * Allows reusing the exact HirePath AI™ Hono backend queries on Vercel Functions.
 */
import { neon } from "@neondatabase/serverless";

export interface RunResult {
  success: boolean;
  meta: {
    last_row_id: number;
    changes: number;
  };
}

export interface AllResult<T = Record<string, unknown>> {
  results: T[];
  success: boolean;
}

export interface PreparedStatement {
  bind(...values: unknown[]): PreparedStatement;
  first<T = Record<string, unknown>>(): Promise<T | null>;
  all<T = Record<string, unknown>>(): Promise<AllResult<T>>;
  run(): Promise<RunResult>;
  _sql: string;
  _params: unknown[];
}

export interface DbClient {
  prepare(sql: string): PreparedStatement;
  batch(stmts: PreparedStatement[]): Promise<unknown[]>;
}

const TABLES_WITH_SERIAL_ID = new Set([
  "users",
  "activity_logs",
  "payments",
  "user_outputs",
  "stored_files",
  "contact_messages",
  "portfolios",
]);

function toPgSql(sqliteSql: string): { pgSql: string; expectsId: boolean } {
  // Convert D1 positional placeholders (?1, ?2, ...) to Postgres ($1, $2, ...)
  let pgSql = sqliteSql.replace(/\?(\d+)/g, (_m, n) => `$${n}`).trim();
  let expectsId = false;

  // Append RETURNING id on INSERT into tables that have a SERIAL PRIMARY KEY id
  const insertMatch = pgSql.match(/^INSERT\s+INTO\s+([a-zA-Z_][a-zA-Z0-9_]*)\b/i);
  if (insertMatch && !/\bRETURNING\b/i.test(pgSql)) {
    const tbl = insertMatch[1].toLowerCase();
    if (TABLES_WITH_SERIAL_ID.has(tbl)) {
      pgSql = `${pgSql.replace(/;$/, "")} RETURNING id`;
      expectsId = true;
    }
  }

  return { pgSql, expectsId };
}

let _sqlClient: ReturnType<typeof neon> | null = null;

function getSql() {
  if (!_sqlClient) {
    const url = process.env.DATABASE_URL || process.env.POSTGRES_URL;
    if (!url) {
      throw new Error("DATABASE_URL is not configured in Vercel environment variables.");
    }
    _sqlClient = neon(url);
  }
  return _sqlClient;
}

async function execQuery(
  rawSql: string,
  params: unknown[]
): Promise<{ rows: Record<string, unknown>[]; expectsId: boolean }> {
  const sql = getSql();
  const { pgSql, expectsId } = toPgSql(rawSql);
  const res = await (sql as unknown as {
    query: (q: string, p?: unknown[]) => Promise<Record<string, unknown>[]>;
  }).query(pgSql, params);
  return { rows: Array.isArray(res) ? res : [], expectsId };
}

function makeStatement(rawSql: string, params: unknown[] = []): PreparedStatement {
  return {
    _sql: rawSql,
    _params: params,
    bind(...values: unknown[]) {
      return makeStatement(rawSql, values);
    },
    async first<T = Record<string, unknown>>(): Promise<T | null> {
      const { rows } = await execQuery(rawSql, params);
      return (rows[0] as T | undefined) ?? null;
    },
    async all<T = Record<string, unknown>>(): Promise<AllResult<T>> {
      const { rows } = await execQuery(rawSql, params);
      return { results: rows as T[], success: true };
    },
    async run(): Promise<RunResult> {
      const { rows, expectsId } = await execQuery(rawSql, params);
      const lastId =
        expectsId && rows[0] && rows[0].id !== undefined ? Number(rows[0].id) : 0;
      return {
        success: true,
        meta: {
          last_row_id: Number.isFinite(lastId) ? lastId : 0,
          changes: rows.length,
        },
      };
    },
  };
}

let _db: DbClient | null = null;

export function getDb(): DbClient {
  if (!_db) {
    _db = {
      prepare(sql: string) {
        return makeStatement(sql);
      },
      async batch(stmts: PreparedStatement[]) {
        const results: unknown[] = [];
        for (const s of stmts) {
          results.push(await s.run());
        }
        return results;
      },
    };
  }
  return _db;
}

export async function isDbConfigured(): Promise<boolean> {
  return Boolean(process.env.DATABASE_URL || process.env.POSTGRES_URL);
}
