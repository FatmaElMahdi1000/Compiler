import { defineConfig } from 'drizzle-kit';

// Local practice: load .env from this folder. CI/deploys would set it directly.
try {
    process.loadEnvFile();
} catch {
    // no .env: fine for `generate`, not for `migrate`
}

export default defineConfig({
    dialect: 'postgresql',
    // Each module owns its table in infrastructure/schema.ts.
    schema: './src/modules/[!_]*/infrastructure/schema.ts',
    out: './src/shared/db/migrations',
    dbCredentials: { url: process.env.DATABASE_URL ?? '' },
    strict: true,
    verbose: true,
});

