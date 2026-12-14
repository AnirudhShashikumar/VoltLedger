import { z } from 'zod';

export const recordId = z.coerce.number().int().min(1).max(4294967295);
const month = z.string().regex(/^[1-9]\d{3}-(0[1-9]|1[0-2])$/);
const optionalId = z.union([z.literal(''), recordId]).optional();
const optionalDate = z.union([z.iso.date(), z.literal('')]).optional();
export const recordStates = [
  'ACTIVE',
  'INACTIVE',
  'RETIRED',
  'PAID',
  'PARTIALLY PAID',
  'UNPAID',
  'OVERDUE',
  'OPEN',
  'IN_PROGRESS',
  'UNRESOLVED',
  'RESOLVED',
] as const;
export const recordFilter = z
  .object({
    q: z.string().trim().max(80).optional(),
    page: z.coerce.number().int().min(1).max(400).default(1),
    id: recordId.optional(),
    month: z.union([month, z.literal('')]).optional(),
    state: z.union([z.enum(recordStates), z.literal('')]).optional(),
    deleted: z.literal('1').optional(),
    owner: optionalId,
    meter: optionalId,
    from: optionalDate,
    to: optionalDate,
    context: z.enum(['', 'general', 'bill']).optional(),
    sort: z.enum(['newest', 'oldest']).optional(),
    forBill: optionalId,
  })
  .refine(({ from, to }) => !from || !to || from <= to);

export const reportFilter = z
  .object({ first: month, last: month })
  .refine(({ first, last }) => first <= last);
