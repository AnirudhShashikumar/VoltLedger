import 'server-only';
import { z } from 'zod';
import type { Actor } from '@/server/auth/registry';
import { rows } from '@/server/db/client';

export const searchTerm = z.string().trim().min(2).max(64);
const definitions = {
  consumers: {
    title: 'name',
    subtitle: 'reference',
    source:
      'SELECT consumer_id id, consumer_id owner, full_name name, consumer_ref reference FROM consumer',
  },
  meters: {
    title: 'meter',
    subtitle: 'name',
    source:
      'SELECT m.meter_id id,m.consumer_id owner,m.meter_number meter,c.full_name name FROM meter m JOIN consumer c USING(consumer_id)',
  },
  bills: {
    title: 'name',
    subtitle: 'meter',
    source:
      'SELECT b.bill_id id,m.consumer_id owner,c.full_name name,m.meter_number meter FROM bill b JOIN meter m USING(meter_id) JOIN consumer c USING(consumer_id)',
  },
  payments: {
    title: 'receipt',
    subtitle: 'name',
    source:
      'SELECT p.payment_id id,m.consumer_id owner,p.receipt_ref receipt,c.full_name name FROM payment p JOIN bill b USING(bill_id) JOIN meter m USING(meter_id) JOIN consumer c USING(consumer_id)',
  },
  complaints: {
    title: 'subject',
    subtitle: 'status',
    source:
      'SELECT q.complaint_id id,COALESCE(q.general_consumer_id,m.consumer_id) owner,q.subject,q.status FROM complaint q LEFT JOIN bill b USING(bill_id) LEFT JOIN meter m USING(meter_id)',
  },
} as const;

export async function globalSearch(actor: Actor, query: string) {
  const needle = searchTerm.parse(query);
  const results = await Promise.all(
    Object.entries(definitions)
      .filter(([area]) => actor.role === 'ADMIN' || area !== 'consumers')
      .map(async ([area, item]) => {
        const owner = actor.role === 'CONSUMER' ? [actor.consumerId] : [];
        const scope = owner.length ? ' WHERE owner=?' : '';
        const found = await rows(
          actor.role,
          'SELECT id, ' +
            item.title +
            ' AS title, ' +
            item.subtitle +
            ' AS subtitle FROM (' +
            'SELECT scoped.* FROM (' +
            item.source +
            ') scoped' +
            scope +
            ' ORDER BY id DESC LIMIT 500' +
            ") recent WHERE id=CAST(? AS UNSIGNED) OR LOCATE(?,CONCAT_WS(' '," +
            item.title +
            ',' +
            item.subtitle +
            '))>0 ORDER BY id DESC LIMIT 4',
          [...owner, /^\d{1,10}$/.test(needle) ? needle : '0', needle],
        );
        return found.map((value) => ({
          area,
          id: String(value.id),
          title: String(value.title),
          subtitle: String(value.subtitle),
        }));
      }),
  );
  return results.flat();
}
