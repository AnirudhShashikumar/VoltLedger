import 'server-only';

import { z } from 'zod';
import { rows, type SqlValue } from '@/server/db/client';
import type { Actor } from '@/server/auth/registry';
import { changeIdentities } from '@/server/auth/registry';

const id = z.coerce.number().int().min(1).max(4294967295);
const text = (max: number) => z.string().trim().min(1).max(max);
const email = z.union([z.literal(''), z.email().max(254)]);
const date = z.iso.date();
const month = date.refine(
  (value) => value.endsWith('-01'),
  'Use the first day of the month',
);
const decimal = (integer: number, scale: number) =>
  z
    .string()
    .regex(new RegExp('^\\d{1,' + integer + '}(?:\\.\\d{1,' + scale + '})?$'));
const customer = {
  name: text(120),
  phone: text(24),
  email,
  address: text(255),
};

const commands = {
  'create-consumer': z.strictObject({ reference: text(24), ...customer }),
  'update-consumer': z.strictObject({
    id,
    revision: z.string().regex(/^[0-9a-f]{64}$/),
    ...customer,
    status: z.enum(['ACTIVE', 'INACTIVE']),
  }),
  'delete-consumer': z.strictObject({ id }),
  'register-meter': z.strictObject({
    owner: id,
    meter: text(32),
    installed: date,
  }),
  'retire-meter': z.strictObject({ id }),
  'record-reading': z.strictObject({
    meter: id,
    month,
    reading: decimal(9, 3),
    correct: z.enum(['0', '1']),
  }),
  'publish-tariff': z.strictObject({
    month,
    bands: z
      .array(
        z.strictObject({
          lower_kwh: decimal(9, 3),
          rate_inr_per_kwh: decimal(4, 4),
        }),
      )
      .min(2)
      .max(32),
  }),
  'issue-bill': z.strictObject({
    meter: id,
    month,
    issued: date,
    due: z.union([date, z.literal('')]),
  }),
  'post-payment': z.strictObject({
    bill: id,
    reference: text(32),
    amount: decimal(14, 2).refine((value) => /[1-9]/.test(value)),
    method: z.enum(['CASH', 'UPI', 'BANK_TRANSFER']),
  }),
  transition: z
    .strictObject({
      id,
      expected: z.enum(['OPEN', 'IN_PROGRESS']),
      status: z.enum(['IN_PROGRESS', 'RESOLVED']),
      note: z.string().trim().max(500),
    })
    .refine((value) =>
      value.status === 'RESOLVED'
        ? value.note.length > 0
        : value.note.length === 0,
    ),
  'file-complaint': z.strictObject({
    bill: z.union([z.literal(''), id]),
    subject: text(120),
    description: text(1000),
  }),
};

export type Command = keyof typeof commands;
export function commandOf(value: string): Command | null {
  return Object.hasOwn(commands, value) ? (value as Command) : null;
}

export async function execute(command: Command, input: unknown, actor: Actor) {
  if (
    command === 'file-complaint'
      ? actor.role !== 'CONSUMER'
      : actor.role !== 'ADMIN'
  ) {
    throw new OperationError(
      'You do not have permission for this operation.',
      403,
    );
  }
  const call = (sql: string, params: SqlValue[]) =>
    rows(actor.role, sql, params);
  try {
    switch (command) {
      case 'create-consumer': {
        const v = commands[command].parse(input);
        await call('CALL app_create_consumer(?,?,?,?,?)', [
          v.reference,
          v.name,
          v.phone,
          v.email || null,
          v.address,
        ]);
        break;
      }
      case 'update-consumer': {
        const v = commands[command].parse(input);
        await call('CALL app_update_consumer(?,?,?,?,?,?,?)', [
          v.id,
          v.revision,
          v.name,
          v.phone,
          v.email || null,
          v.address,
          v.status,
        ]);
        break;
      }
      case 'delete-consumer': {
        const v = commands[command].parse(input);
        await changeIdentities(async (registry) => {
          if (
            registry.users.some(
              (user) =>
                user.actor.role === 'CONSUMER' &&
                user.actor.consumerId === v.id,
            ) ||
            registry.invitations.some((invite) => invite.consumerId === v.id)
          ) {
            throw new OperationError(
              'Remove the identity binding before deleting this consumer.',
              409,
            );
          }
          await call('CALL app_delete_consumer(?)', [v.id]);
        });
        break;
      }
      case 'register-meter': {
        const v = commands[command].parse(input);
        await call('CALL app_register_meter(?,?,?)', [
          v.owner,
          v.meter,
          v.installed,
        ]);
        break;
      }
      case 'retire-meter': {
        const v = commands[command].parse(input);
        await call('CALL app_retire_meter(?)', [v.id]);
        break;
      }
      case 'record-reading': {
        const v = commands[command].parse(input);
        await call('CALL record_reading(?,?,?,?)', [
          v.meter,
          v.month,
          v.reading,
          Number(v.correct),
        ]);
        break;
      }
      case 'publish-tariff': {
        const v = commands[command].parse(input);
        await call('CALL publish_tariff(?,?)', [
          v.month,
          JSON.stringify(v.bands),
        ]);
        break;
      }
      case 'issue-bill': {
        const v = commands[command].parse(input);
        await call('CALL issue_bill(?,?,?,?)', [
          v.meter,
          v.month,
          v.issued,
          v.due || null,
        ]);
        break;
      }
      case 'post-payment': {
        const v = commands[command].parse(input);
        await call('CALL post_payment(?,?,?,?,?)', [
          v.bill,
          v.reference,
          v.amount,
          v.method,
          null,
        ]);
        break;
      }
      case 'transition': {
        const v = commands[command].parse(input);
        await call('CALL transition_complaint(?,?,?,?)', [
          v.id,
          v.expected,
          v.status,
          v.note || null,
        ]);
        break;
      }
      case 'file-complaint': {
        const v = commands[command].parse(input);
        if (actor.role !== 'CONSUMER')
          throw new OperationError('Access denied.', 403);
        await call('CALL file_complaint(?,?,?,?)', [
          actor.consumerId,
          v.bill || null,
          v.subject,
          v.description,
        ]);
        break;
      }
    }
  } catch (error) {
    throw publicError(error);
  }
}

export class OperationError extends Error {
  constructor(
    message: string,
    readonly status: number,
  ) {
    super(message);
  }
}

const known = new Set([
  'Consumer changed or was removed',
  'Consumer is unavailable',
  'Consumer has dependent records',
  'Canonical consumers are preserved',
  'Meter owner must be active',
  'Meter installation date is invalid',
  'Meter is unavailable or already retired',
  'Invalid progressive tariff schedule',
  'Tariff publication is busy',
  'Tariff month must follow all published tariffs and posted bill months',
  'Observation is outside an active meter period',
  'Observation already exists or has nothing to correct',
  'A posted bill pins this observation',
  'Observation would make the register decrease',
  'Invalid billing month or issue date',
  'Bill must follow period closure and precede its due date',
  'Tariff selection is busy',
  'Meter does not exist or predates eligibility for the period',
  'Bill already exists for this meter and month',
  'Both boundary observations are required',
  'Closing observation is below the opening reading',
  'No tariff applies to this billing month',
  'Bill is unavailable',
  'Payment must be posted between issue and the current time',
  'Receipt is already used for a different payment',
  'Payment exceeds the outstanding balance',
  'Bill is unavailable to this consumer',
  'Complaint is unavailable or its state has changed',
  'Invalid complaint transition',
]);

export function publicError(error: unknown) {
  if (error instanceof OperationError) return error;
  if (error instanceof z.ZodError)
    return new OperationError(
      'Review the required fields and their formats.',
      400,
    );
  const sql = error as { code?: string; sqlMessage?: string };
  if (sql?.code === 'ER_DUP_ENTRY')
    return new OperationError('This reference or record already exists.', 409);
  if (sql?.code === 'ER_ROW_IS_REFERENCED_2')
    return new OperationError('Other records depend on this item.', 409);
  if (
    sql?.code === 'ER_NO_REFERENCED_ROW_2' ||
    sql?.code === 'ER_CHECK_CONSTRAINT_VIOLATED'
  ) {
    return new OperationError(
      'The record violates an integrity rule. Check its values and references.',
      409,
    );
  }
  if (
    sql?.code === 'ER_SIGNAL_EXCEPTION' &&
    sql.sqlMessage &&
    known.has(sql.sqlMessage)
  ) {
    return new OperationError(
      sql.sqlMessage,
      sql.sqlMessage === 'Bill is unavailable to this consumer' ? 404 : 409,
    );
  }
  console.error(
    'VoltLedger operation failed',
    typeof sql?.code === 'string' ? sql.code : 'unclassified',
  );
  return new OperationError(
    'The operation could not be completed. Check service availability and retry.',
    503,
  );
}
