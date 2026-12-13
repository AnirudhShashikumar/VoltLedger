import 'server-only';

import { randomBytes } from 'node:crypto';
import { cookies, headers } from 'next/headers';
import { redirect } from 'next/navigation';
import { rows } from '@/server/db/client';
import {
  type Actor,
  readIdentities,
  tokenHash,
  usernameSchema,
  validPassword,
} from './registry.ts';

const cookie = 'voltledger_session';
type Session = {
  username: string;
  hash: string;
  expires: number;
  idle: number;
};
const globalState = globalThis as typeof globalThis & {
  voltledgerSessions?: Map<string, Session>;
  voltledgerAttempts?: Map<string, { count: number; expires: number }>;
  voltledgerHashes?: number;
};
const sessions = (globalState.voltledgerSessions ??= new Map());
const attempts = (globalState.voltledgerAttempts ??= new Map());
const idle = 30 * 60 * 1000;

export async function requireOrigin() {
  const origin = (await headers()).get('origin');
  const allowed = process.env.VOLTLEDGER_ORIGIN;
  if (!allowed || origin !== allowed)
    throw new Error('Request origin was rejected.');
}

export async function signIn(usernameInput: string, password: string) {
  const parsed = usernameSchema.safeParse(usernameInput);
  const username = parsed.success ? parsed.data : '';
  const now = Date.now();
  for (const [key, value] of attempts)
    if (value.expires < now) attempts.delete(key);
  const general = attempts.get('*') ?? { count: 0, expires: now + 60_000 };
  const perUser = attempts.get(username) ?? {
    count: 0,
    expires: now + 10 * 60_000,
  };
  if (
    general.count >= 25 ||
    perUser.count >= 5 ||
    (globalState.voltledgerHashes ?? 0) >= 2
  )
    return null;
  general.count++;
  perUser.count++;
  attempts.set('*', general);
  attempts.set(username, perUser);
  globalState.voltledgerHashes = (globalState.voltledgerHashes ?? 0) + 1;
  try {
    const user = (await readIdentities()).users.find(
      (item) => item.username === username && !item.disabled,
    );
    if (!(await validPassword(password, user?.hash)) || !user) return null;
    if (user.actor.role === 'CONSUMER' && !(await consumerExists(user.actor)))
      return null;
    const jar = await cookies();
    const previous = jar.get(cookie);
    if (previous) sessions.delete(tokenHash(previous.value));
    for (const [key, value] of sessions)
      if (value.expires < now || value.idle < now) sessions.delete(key);
    if (sessions.size >= 500) return null;
    const token = randomBytes(32).toString('base64url');
    sessions.set(tokenHash(token), {
      username,
      hash: user.hash,
      expires: now + 28_800_000,
      idle: now + idle,
    });
    jar.set(cookie, token, {
      httpOnly: true,
      sameSite: 'strict',
      path: '/',
      maxAge: 28_800,
      secure: process.env.VOLTLEDGER_ORIGIN?.startsWith('https:') ?? false,
    });
    attempts.delete(username);
    return user.actor;
  } finally {
    globalState.voltledgerHashes = (globalState.voltledgerHashes ?? 1) - 1;
  }
}

async function consumerExists(actor: Extract<Actor, { role: 'CONSUMER' }>) {
  return (
    (
      await rows(
        'CONSUMER',
        "SELECT consumer_id FROM consumer WHERE consumer_id = ? AND consumer_ref = ? AND status = 'ACTIVE'",
        [actor.consumerId, actor.consumerRef],
      )
    ).length === 1
  );
}

export async function currentActor(): Promise<Actor | null> {
  const token = (await cookies()).get(cookie)?.value;
  if (!token) return null;
  const key = tokenHash(token);
  const session = sessions.get(key);
  const now = Date.now();
  if (!session || session.expires <= now || session.idle <= now) {
    sessions.delete(key);
    return null;
  }
  const account = (await readIdentities()).users.find(
    (user) =>
      user.username === session.username &&
      !user.disabled &&
      user.hash === session.hash,
  );
  if (
    !account ||
    (account.actor.role === 'CONSUMER' &&
      !(await consumerExists(account.actor)))
  ) {
    sessions.delete(key);
    return null;
  }
  session.idle = now + idle;
  return account.actor;
}

export async function requireActor() {
  const actor = await currentActor();
  if (!actor) redirect('/login');
  return actor;
}

export async function signOut() {
  const jar = await cookies();
  const token = jar.get(cookie)?.value;
  if (token) sessions.delete(tokenHash(token));
  jar.delete(cookie);
}
