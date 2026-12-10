import {z} from 'zod';
const schema = z.object
({
    APP_ENV: z.enum(['development']).default('development'),
    DATABASE_URL: z.url({protocol: /^postgres(ql)?$/})

});

export type Env = z.infer<typeof schema>;

export function getEnv(): Env {
    try {
        process.loadEnvFile();
    } catch {
        // Already supplied by the shell.
    }
    const cleaned = Object.fromEntries(Object.entries(process.env).filter(([, v]) => v !== ''));
    return schema.parse(cleaned);
}
