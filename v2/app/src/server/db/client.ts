import 'server-only';

import {
  createPool,
  type Pool,
  type PoolConnection,
  type RowDataPacket,
  type TypedParameterValue,
} from 'mysql2/promise';
import { readServerEnvironment } from '@/server/config/environment';

export type Role = 'ADMIN' | 'CONSUMER';
export type SqlValue = string | number | null | TypedParameterValue;
export type Row = RowDataPacket & Record<string, unknown>;

const pools = new Map<Role, Pool>();
const defaultSocket = '/tmp/mysql.sock';

export async function withDatabase<T>(
  role: Role,
  operation: (connection: PoolConnection) => Promise<T>,
): Promise<T> {
  const { database } = readServerEnvironment();
  if (!database.enabled) throw new Error('Database integration is disabled.');

  const account = database.name + (role === 'ADMIN' ? '_admin' : '_consumer');
  const password =
    role === 'ADMIN'
      ? database.password
      : process.env.VOLTLEDGER_CONSUMER_DB_PASSWORD;
  const serverUuid = process.env.VOLTLEDGER_DB_SERVER_UUID;
  const socket = process.env.VOLTLEDGER_DB_SOCKET ?? defaultSocket;
  if (
    database.user !== database.name + '_admin' ||
    !password?.trim() ||
    !serverUuid ||
    !/^[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}$/.test(serverUuid) ||
    socket !== defaultSocket
  ) {
    throw new Error('The isolated database profile is incomplete or invalid.');
  }

  let pool = pools.get(role);
  if (!pool) {
    pool = createPool({
      socketPath: socket,
      user: account,
      password,
      database: database.name,
      charset: 'utf8mb4',
      timezone: 'Z',
      dateStrings: true,
      decimalNumbers: false,
      supportBigNumbers: true,
      bigNumberStrings: true,
      multipleStatements: false,
      connectionLimit: 4,
      queueLimit: 12,
      connectTimeout: 2500,
    });
    pools.set(role, pool);
  }

  const connection = await pool.getConnection();
  let verified = false;
  try {
    const [result] = await connection.query<Row[]>(`
      SELECT DATABASE() AS target, CURRENT_USER() AS account, VERSION() AS version,
      @@server_uuid AS server, @@socket AS socket, @@foreign_key_checks AS fk,
      @@unique_checks AS uk, @@autocommit AS automatic, @@partial_revokes AS partial_revokes,
      CURRENT_ROLE() AS active_role
    `);
    const identity = result[0];
    if (
      !identity ||
      identity.target !== database.name ||
      identity.account !== account + '@localhost' ||
      identity.version !== '8.4.13' ||
      identity.server !== serverUuid ||
      identity.socket !== socket ||
      Number(identity.fk) !== 1 ||
      Number(identity.uk) !== 1 ||
      Number(identity.automatic) !== 1 ||
      Number(identity.partial_revokes) !== 0 ||
      identity.active_role !== 'NONE'
    ) {
      throw new Error('Database identity or session verification failed.');
    }
    await connection.query("SET SESSION time_zone = '+00:00'");
    verified = true;
    return await operation(connection);
  } catch (error) {
    if ((error as { code?: string })?.code === 'PROTOCOL_SEQUENCE_TIMEOUT')
      verified = false;
    throw error;
  } finally {
    if (verified) connection.release();
    else connection.destroy();
  }
}

export async function rows(
  role: Role,
  sql: string,
  values: SqlValue[] = [],
): Promise<Row[]> {
  return withDatabase(role, async (connection) => {
    const [result] = await connection.execute<Row[]>(
      { sql, timeout: 15000 },
      values,
    );
    return result;
  });
}
