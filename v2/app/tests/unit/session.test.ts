import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';

const state = vi.hoisted(() => ({
  token: undefined as string | undefined,
  origin: 'http://127.0.0.1:3000',
  known: true,
  set: vi.fn(),
}));
vi.mock('next/headers', () => ({
  headers: async () => new Headers({ origin: state.origin }),
  cookies: async () => ({
    get: () => (state.token ? { value: state.token } : undefined),
    set: state.set.mockImplementation((_name, value) => {
      state.token = value;
    }),
    delete: () => {
      state.token = undefined;
    },
  }),
}));
vi.mock('@/server/auth/registry.ts', async (importOriginal) => {
  const actual =
    await importOriginal<typeof import('@/server/auth/registry.ts')>();
  return {
    ...actual,
    readIdentities: async () => ({
      users: state.known
        ? [
            {
              username: 'demo-admin',
              hash: 'test-hash',
              disabled: false,
              actor: { role: 'ADMIN' },
            },
          ]
        : [],
    }),
    validPassword: async () => true,
  };
});
import {
  currentActor,
  requireOrigin,
  signIn,
  signOut,
} from '@/server/auth/session';

describe('opaque session lifecycle', () => {
  beforeEach(() => {
    vi.useFakeTimers();
    vi.setSystemTime(new Date('2026-12-13T06:00:00Z'));
    vi.stubEnv('VOLTLEDGER_ORIGIN', 'http://127.0.0.1:3000');
    state.token = undefined;
    state.origin = 'http://127.0.0.1:3000';
    state.known = true;
  });
  afterEach(() => {
    vi.useRealTimers();
    vi.unstubAllEnvs();
  });
  it('rotates the opaque credential and invalidates the old session', async () => {
    await signIn('demo-admin', 'test password local');
    const old = state.token;
    expect(old).toMatch(/^[A-Za-z0-9_-]{43}$/);
    await signIn('demo-admin', 'test password local');
    expect(state.token).not.toBe(old);
    const fresh = state.token;
    state.token = old;
    await expect(currentActor()).resolves.toBeNull();
    state.token = fresh;
    await expect(currentActor()).resolves.toEqual({ role: 'ADMIN' });
    expect(state.set).toHaveBeenLastCalledWith(
      'voltledger_session',
      fresh,
      expect.objectContaining({
        httpOnly: true,
        sameSite: 'strict',
        path: '/',
        secure: false,
      }),
    );
    await signOut();
    state.token = fresh;
    await expect(currentActor()).resolves.toBeNull();
  });
  it('expires the session on inactivity and after absolute expiration', async () => {
    await signIn('demo-admin', 'test password local');
    vi.advanceTimersByTime(30 * 60 * 1000);
    await expect(currentActor()).resolves.toBeNull();
    await signIn('demo-admin', 'test password local');
    for (let i = 0; i < 16; i++) {
      vi.advanceTimersByTime(29 * 60 * 1000);
      await expect(currentActor()).resolves.toEqual({ role: 'ADMIN' });
    }
    vi.advanceTimersByTime(16 * 60 * 1000);
    await expect(currentActor()).resolves.toBeNull();
  });
  it('revokes a missing account and rejects a foreign origin', async () => {
    await signIn('demo-admin', 'test password local');
    state.known = false;
    await expect(currentActor()).resolves.toBeNull();
    state.origin = 'http://other.invalid';
    await expect(requireOrigin()).rejects.toThrow(
      'Request origin was rejected.',
    );
  });
});
