import 'server-only';

import { createHash, randomBytes, scrypt, timingSafeEqual } from 'node:crypto';
import {
  lstat,
  mkdir,
  readFile,
  rename,
  rmdir,
  unlink,
  writeFile,
} from 'node:fs/promises';
import path from 'node:path';
import { z } from 'zod';

const cost = { N: 131072, r: 8, p: 1, maxmem: 160 * 1024 * 1024 };
function derive(password: string, salt: Buffer): Promise<Buffer> {
  return new Promise((resolve, reject) => {
    scrypt(password, salt, 64, cost, (error, key) => {
      if (error) reject(error);
      else resolve(key);
    });
  });
}
const actor = z.discriminatedUnion('role', [
  z.object({ role: z.literal('ADMIN') }),
  z.object({
    role: z.literal('CONSUMER'),
    consumerId: z.number().int().positive(),
    consumerRef: z.string(),
  }),
]);
const registry = z.object({
  users: z.array(
    z.object({
      username: z.string(),
      actor,
      hash: z.string(),
      disabled: z.boolean(),
    }),
  ),
  invitations: z.array(
    z.object({
      hash: z.string(),
      username: z.string(),
      consumerId: z.number().int().positive(),
      consumerRef: z.string(),
      expires: z.number(),
    }),
  ),
});

export type Actor = z.infer<typeof actor>;
type Registry = z.infer<typeof registry>;
export const usernameSchema = z
  .string()
  .trim()
  .toLowerCase()
  .regex(/^[a-z0-9][a-z0-9._-]{2,39}$/);
export const passwordSchema = z.string().min(12).max(128);
export const tokenHash = (token: string) =>
  createHash('sha256').update(token).digest('hex');

const mode = () =>
  z.enum(['development', 'test']).parse(process.env.VOLTLEDGER_MODE);
async function privatePath() {
  const dir = path.resolve('.local');
  await mkdir(dir, { mode: 0o700, recursive: true });
  const stat = await lstat(dir);
  if (
    !stat.isDirectory() ||
    (stat.mode & 0o077) !== 0 ||
    stat.uid !== process.getuid?.()
  ) {
    throw new Error(
      'The identity directory must be owned by this user with mode 0700.',
    );
  }
  const selected = mode();
  const run = process.env.VOLTLEDGER_TEST_RUN;
  if (run && (selected !== 'test' || !/^[a-f0-9]{12}$/.test(run)))
    throw new Error('Invalid test identity profile.');
  return path.join(
    dir,
    selected + '-identity' + (run ? '-' + run : '') + '.json',
  );
}

export async function readIdentities(): Promise<Registry> {
  const file = await privatePath();
  try {
    const stat = await lstat(file);
    if (
      !stat.isFile() ||
      (stat.mode & 0o077) !== 0 ||
      stat.uid !== process.getuid?.()
    ) {
      throw new Error('Identity file must be private.');
    }
    return registry.parse(JSON.parse(await readFile(file, 'utf8')));
  } catch (error) {
    if ((error as NodeJS.ErrnoException).code === 'ENOENT')
      return { users: [], invitations: [] };
    throw error;
  }
}

export async function changeIdentities<T>(
  change: (data: Registry) => T | Promise<T>,
): Promise<T> {
  const file = await privatePath();
  const lock = file + '.lock';
  await mkdir(lock, { mode: 0o700 });
  const temp = file + '.' + randomBytes(12).toString('hex');
  try {
    const state = await readIdentities();
    const result = await change(state);
    await writeFile(temp, JSON.stringify(registry.parse(state)), {
      mode: 0o600,
      flag: 'wx',
      flush: true,
    });
    await rename(temp, file);
    return result;
  } finally {
    await unlink(temp).catch(() => {});
    await rmdir(lock);
  }
}

export async function hashPassword(password: string) {
  const salt = randomBytes(16);
  const hash = await derive(passwordSchema.parse(password), salt);
  return salt.toString('hex') + ':' + hash.toString('hex');
}

export async function validPassword(password: string, record?: string) {
  const stored = record ?? '0'.repeat(32) + ':' + '0'.repeat(128);
  if (
    !/^[0-9a-f]{32}:[0-9a-f]{128}$/.test(stored) ||
    !passwordSchema.safeParse(password).success
  )
    return false;
  const result = await derive(
    password,
    Buffer.from(stored.slice(0, 32), 'hex'),
  );
  return (
    timingSafeEqual(result, Buffer.from(stored.slice(33), 'hex')) &&
    record !== undefined
  );
}
