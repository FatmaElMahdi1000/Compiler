import { drizzle } from 'drizzle-orm/node-postgres';
import { Pool } from 'pg';
import { getEnv } from '../shared/config/env';

const pool = new Pool({ connectionString: getEnv().DATABASE_URL });

export const db = drizzle(pool);
