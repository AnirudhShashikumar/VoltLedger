import { z } from 'zod';

export const recordId = z.coerce.number().int().min(1).max(4294967295);
const month = z.string().regex(/^[1-9]\d{3}-(0[1-9]|1[0-2])$/);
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
  'RESOLVED',
] as const;
export const recordFilter = z.object({
  q: z.string().trim().max(80).optional(),
  page: z.coerce.number().int().min(1).max(400).default(1),
  id: recordId.optional(),
  month: z.union([month, z.literal('')]).optional(),
  state: z.union([z.enum(recordStates), z.literal('')]).optional(),
  deleted: z.literal('1').optional(),
});

export const reportFilter = z
  .object({ first: month, last: month })
  .refine(({ first, last }) => first <= last);
