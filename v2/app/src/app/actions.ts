'use server';

import { randomBytes } from 'node:crypto';
import { redirect } from 'next/navigation';
import { revalidatePath } from 'next/cache';
import {
  requireActor,
  requireOrigin,
  signIn,
  signOut,
} from '@/server/auth/session';
import {
  changeIdentities,
  hashPassword,
  passwordSchema,
  tokenHash,
  usernameSchema,
} from '@/server/auth/registry';
import { rows } from '@/server/db/client';
import {
  commandOf,
  execute,
  OperationError,
  publicError,
} from '@/server/operations/write';

export type Feedback = {
  error?: string;
  success?: string;
  activation?: string;
};

export async function login(
  _state: Feedback,
  form: FormData,
): Promise<Feedback> {
  try {
    await requireOrigin();
    if (
      !(await signIn(
        String(form.get('username') ?? ''),
        String(form.get('password') ?? ''),
      ))
    ) {
      return {
        error: 'Sign-in failed. Check your credentials or try again shortly.',
      };
    }
  } catch {
    return { error: 'Sign-in is unavailable. Try again shortly.' };
  }
  redirect('/workspace');
}

export async function logout() {
  await requireOrigin();
  await signOut();
  redirect('/login');
}

export async function activate(
  _state: Feedback,
  form: FormData,
): Promise<Feedback> {
  try {
    await requireOrigin();
    const username = usernameSchema.parse(form.get('username'));
    const token = String(form.get('token') ?? '');
    if (!/^[A-Za-z0-9_-]{43}$/.test(token))
      throw new Error('Invalid invitation');
    const password = passwordSchema.parse(form.get('password'));
    await changeIdentities(async (registry) => {
      const digest = tokenHash(token);
      const invitation = registry.invitations.find(
        (item) =>
          item.username === username &&
          item.hash === digest &&
          Date.now() < item.expires,
      );
      if (
        !invitation ||
        registry.users.some(
          (user) =>
            user.username === username ||
            (user.actor.role === 'CONSUMER' &&
              user.actor.consumerId === invitation.consumerId),
        )
      ) {
        throw new Error('Unavailable invitation');
      }
      const active = await rows(
        'CONSUMER',
        "SELECT consumer_id FROM consumer WHERE consumer_id=? AND consumer_ref=? AND status='ACTIVE'",
        [invitation.consumerId, invitation.consumerRef],
      );
      if (active.length !== 1) throw new Error('Unavailable account');
      registry.users.push({
        username,
        hash: await hashPassword(password),
        disabled: false,
        actor: {
          role: 'CONSUMER',
          consumerId: invitation.consumerId,
          consumerRef: invitation.consumerRef,
        },
      });
      registry.invitations = registry.invitations.filter(
        (item) => item.hash !== digest,
      );
    });
  } catch {
    return {
      error:
        'Activation failed. Use a valid invitation and a password of at least 12 characters.',
    };
  }
  redirect('/login?activated=1');
}

export async function administerInvitation(
  _state: Feedback,
  form: FormData,
): Promise<Feedback> {
  const actor = await requireActor();
  if (actor.role !== 'ADMIN') return { error: 'Access denied.' };
  try {
    await requireOrigin();
    const username = usernameSchema.parse(form.get('username'));
    const reference = String(form.get('reference') ?? '').trim();
    if (!reference || reference.length > 24)
      return { error: 'Enter a valid consumer reference.' };
    const token = randomBytes(32).toString('base64url');
    await changeIdentities(async (registry) => {
      const match = await rows(
        'ADMIN',
        "SELECT consumer_id FROM consumer WHERE consumer_ref=? AND status='ACTIVE'",
        [reference],
      );
      const consumerId = Number(match[0]?.consumer_id);
      if (!Number.isSafeInteger(consumerId))
        throw new OperationError('Active consumer was not found.', 404);
      registry.invitations = registry.invitations.filter(
        (item) => item.expires > Date.now(),
      );
      if (
        registry.users.some(
          (user) =>
            user.username === username ||
            (user.actor.role === 'CONSUMER' &&
              user.actor.consumerId === consumerId),
        ) ||
        registry.invitations.some(
          (item) =>
            item.username === username || item.consumerId === consumerId,
        )
      ) {
        throw new OperationError(
          'This username or consumer already has a registration or active invitation.',
          409,
        );
      }
      registry.invitations.push({
        username,
        consumerId,
        consumerRef: reference,
        hash: tokenHash(token),
        expires: Date.now() + 15 * 60_000,
      });
    });
    return {
      success:
        'Invitation created. Share privately with the verified consumer. Expires in 15 minutes.',
      activation: token,
    };
  } catch (error) {
    return { error: publicError(error).message };
  }
}

export async function submit(
  _state: Feedback,
  data: FormData,
): Promise<Feedback> {
  const actor = await requireActor();
  const command = commandOf(String(data.get('command') ?? ''));
  try {
    await requireOrigin();
    if (!command) return { error: 'Unknown operation.' };
    const fields = Object.fromEntries(
      [...data.entries()].filter(
        ([key]) => key !== 'command' && !key.startsWith('$ACTION_'),
      ),
    );
    const input: Record<string, unknown> = fields;
    if (command === 'publish-tariff') {
      const raw = String(fields.bands ?? '');
      if (raw.length > 4096) return { error: 'Use at most 32 tariff bands.' };
      input.bands = raw
        .split(/\r?\n/)
        .filter((line) => line.trim())
        .map((line) => {
          const [lower, rate, extra] = line.split(',');
          return {
            lower_kwh: lower?.trim(),
            rate_inr_per_kwh: extra === undefined ? rate?.trim() : undefined,
          };
        });
    }
    await execute(command, input, actor);
  } catch (error) {
    return { error: publicError(error).message };
  }
  if (command === 'delete-consumer') redirect('/workspace/consumers?deleted=1');
  revalidatePath('/workspace', 'layout');
  return { success: 'Record saved.' };
}
