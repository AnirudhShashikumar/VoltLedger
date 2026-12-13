import 'server-only';

import { TypedParameter } from 'mysql2/promise';

import type { Actor } from '@/server/auth/registry';
import { rows, type SqlValue } from '@/server/db/client';

const bills = `
  SELECT b.bill_id AS id, m.consumer_id AS owner, c.full_name AS consumer,
  m.meter_number AS meter, b.opening_month AS period, b.due_on AS due,
  closes.cumulative_kwh - opens.cumulative_kwh AS usage_kwh, b.posted_amount_inr AS billed,
  COALESCE(p.paid,0.00) AS paid, b.posted_amount_inr-COALESCE(p.paid,0.00) AS outstanding,
  CASE WHEN b.posted_amount_inr=COALESCE(p.paid,0) THEN 'PAID'
       WHEN COALESCE(p.paid,0)>0 THEN 'PARTIALLY PAID' ELSE 'UNPAID' END AS status,
  CASE WHEN b.due_on < clock.as_of AND b.posted_amount_inr>COALESCE(p.paid,0) THEN 'OVERDUE' ELSE '' END AS overdue
  FROM bill b JOIN meter m USING(meter_id) JOIN consumer c USING(consumer_id)
  JOIN meter_reading opens ON (opens.meter_id,opens.reading_month)=(b.meter_id,b.opening_month)
  JOIN meter_reading closes ON (closes.meter_id,closes.reading_month)=(b.meter_id,b.closing_month)
  CROSS JOIN (SELECT CAST(? AS DATE) AS as_of) clock
  LEFT JOIN (
    SELECT bill_id,SUM(amount_inr) AS paid FROM payment
    WHERE posted_at < DATE_SUB(DATE_ADD(CAST(? AS DATE), INTERVAL 1 DAY), INTERVAL 330 MINUTE)
    GROUP BY bill_id
  ) p USING(bill_id)
  WHERE b.issued_on <= clock.as_of`;

const catalogs = {
  consumers: {
    admin: true,
    label: 'Consumers',
    order: 'id DESC',
    sql: 'SELECT consumer_id AS id, consumer_ref AS reference, full_name AS name, contact_phone AS phone, contact_email AS email, postal_address AS address, status, SHA2(JSON_ARRAY(full_name,contact_phone,contact_email,postal_address,status),256) AS revision, consumer_id AS owner FROM consumer',
  },
  meters: {
    admin: false,
    label: 'Meters',
    order: 'id DESC',
    sql: 'SELECT m.meter_id AS id, m.meter_number AS meter, c.full_name AS consumer, m.installed_on AS installed, m.status, m.consumer_id AS owner FROM meter m JOIN consumer c USING(consumer_id)',
  },
  readings: {
    admin: false,
    label: 'Meter readings',
    order: 'month DESC, id DESC',
    sql: 'SELECT r.meter_id AS id, m.meter_number AS meter, c.full_name AS consumer, r.reading_month AS month, r.cumulative_kwh AS cumulative_kwh, m.consumer_id AS owner FROM meter_reading r JOIN meter m USING(meter_id) JOIN consumer c USING(consumer_id)',
  },
  tariffs: {
    admin: true,
    label: 'Tariff schedules',
    order: 'month DESC, lower_kwh',
    sql: 'SELECT tariff_id AS id, effective_month AS month, lower_kwh, LEAD(lower_kwh) OVER (PARTITION BY effective_month ORDER BY lower_kwh) AS upper_kwh, rate_inr_per_kwh AS rate FROM tariff',
  },
  bills: { admin: false, label: 'Bills', order: 'id DESC', sql: bills },
  payments: {
    admin: false,
    label: 'Payments',
    order: 'id DESC',
    sql: 'SELECT p.payment_id AS id, p.bill_id, p.receipt_ref AS receipt, p.amount_inr AS amount, p.posted_at AS posted_utc, p.method, m.consumer_id AS owner, c.full_name AS consumer FROM payment p JOIN bill b USING(bill_id) JOIN meter m USING(meter_id) JOIN consumer c USING(consumer_id)',
  },
  complaints: {
    admin: false,
    label: 'Complaints',
    order: 'id DESC',
    sql: `SELECT q.complaint_id AS id, q.subject, q.description, q.bill_id,
      COALESCE(q.general_consumer_id,m.consumer_id) AS owner,c.full_name AS consumer,
      q.status, q.opened_at AS opened_utc, q.resolution_note AS resolution
      FROM complaint q LEFT JOIN bill b USING(bill_id) LEFT JOIN meter m USING(meter_id)
      JOIN consumer c ON c.consumer_id=COALESCE(q.general_consumer_id,m.consumer_id)`,
  },
  profile: {
    admin: false,
    label: 'My profile',
    order: 'id',
    sql: 'SELECT consumer_id AS id, consumer_ref AS reference, full_name AS name, contact_phone AS phone, contact_email AS email, postal_address AS address, consumer_id AS owner FROM consumer',
  },
} as const;

export type Area = keyof typeof catalogs;
export function areaOf(value: string): Area | null {
  return Object.hasOwn(catalogs, value) ? (value as Area) : null;
}
export function areaInfo(area: Area) {
  return catalogs[area];
}

export const monthColumn = {
  readings: 'month',
  tariffs: 'month',
  bills: 'period',
} as const;
export const areaStates = {
  consumers: ['ACTIVE', 'INACTIVE'],
  meters: ['ACTIVE', 'RETIRED'],
  bills: ['PAID', 'PARTIALLY PAID', 'UNPAID', 'OVERDUE'],
  complaints: ['OPEN', 'IN_PROGRESS', 'RESOLVED'],
} as Partial<Record<Area, readonly string[]>>;

export function cutoff() {
  const liveDate = new Intl.DateTimeFormat('en-CA', {
    timeZone: 'Asia/Kolkata',
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
  }).format(new Date());
  const fixed = process.env.VOLTLEDGER_DEMO_AS_OF;
  if (
    fixed &&
    (!/^\d{4}-\d{2}-\d{2}$/.test(fixed) ||
      !Number.isFinite(Date.parse(fixed)) ||
      new Date(fixed).toISOString().slice(0, 10) !== fixed ||
      fixed > liveDate)
  ) {
    throw new Error('Invalid demonstration cutoff.');
  }
  return { date: fixed || liveDate, fixed: Boolean(fixed) };
}

export async function list(
  area: Area,
  actor: Actor,
  options: {
    q?: string | undefined;
    page?: number;
    id?: number | undefined;
    month?: string | undefined;
    state?: string | undefined;
  } = {},
) {
  const source = areaInfo(area);
  if (source.admin && actor.role !== 'ADMIN') throw new Error('Access denied.');
  const { date } = cutoff();
  const args: SqlValue[] = area === 'bills' ? [date, date] : [];
  const clauses: string[] = [];
  if (actor.role === 'CONSUMER') {
    clauses.push('item.owner = ?');
    args.push(actor.consumerId);
  }
  if (options.id !== undefined) {
    clauses.push('item.id = ?');
    args.push(options.id);
  }
  const column = (monthColumn as Partial<Record<Area, string>>)[area];
  if (options.month && column) {
    clauses.push('item.' + column + ' = ?');
    args.push(options.month + '-01');
  }
  if (options.state && areaStates[area]?.includes(options.state)) {
    clauses.push(
      options.state === 'OVERDUE' ? 'item.overdue = ?' : 'item.status = ?',
    );
    args.push(options.state);
  }
  const q = options.q?.trim().slice(0, 80);
  if (q) {
    const searchable: Record<Area, string> = {
      consumers: "CONCAT_WS(' ',item.name,item.reference,item.status)",
      meters: "CONCAT_WS(' ',item.meter,item.consumer,item.status)",
      readings: "CONCAT_WS(' ',item.meter,item.consumer,item.month)",
      bills:
        "CONCAT_WS(' ',item.meter,item.consumer,item.period,item.status,item.overdue,item.id)",
      tariffs: 'item.month',
      payments: "CONCAT_WS(' ',item.receipt,item.method,item.bill_id)",
      complaints: "CONCAT_WS(' ',item.subject,item.status,item.consumer)",
      profile: 'item.name',
    };
    clauses.push('LOCATE(?, ' + searchable[area] + ') > 0');
    args.push(q);
  }
  const offset = Math.max(0, Math.min(options.page ?? 1, 400) - 1) * 25;
  const where = clauses.length ? ' WHERE ' + clauses.join(' AND ') : '';
  return rows(
    actor.role,
    'SELECT item.* FROM (' +
      source.sql +
      ') item' +
      where +
      ' ORDER BY ' +
      source.order +
      ' LIMIT 26 OFFSET ?',
    [...args, TypedParameter.LONGLONG.unsigned(offset)],
  );
}

export async function dashboard(actor: Actor) {
  const { date } = cutoff();
  const owner = actor.role === 'CONSUMER' ? ' WHERE ledger.owner=?' : '';
  const binding = actor.role === 'CONSUMER' ? [actor.consumerId] : [];
  const [summary, trend, complaints, assets, recent, billStatuses] =
    await Promise.all([
      rows(
        actor.role,
        `SELECT COUNT(*) AS bills, COALESCE(SUM(billed),0.00) AS billed,
      COALESCE(SUM(paid),0.00) AS paid, COALESCE(SUM(outstanding),0.00) AS outstanding,
      COALESCE(ROUND(SUM(paid)/NULLIF(SUM(billed),0)*100,4),0.0000) AS collection_efficiency,
      COALESCE(SUM(usage_kwh),0.000) AS usage_kwh, COALESCE(SUM(overdue='OVERDUE'),0) AS overdue
      FROM (${bills}) ledger${owner}`,
        [date, date, ...binding],
      ),
      rows(
        actor.role,
        `SELECT period, SUM(usage_kwh) AS usage_kwh, SUM(billed) AS billed, SUM(paid) AS paid
      FROM (${bills}) ledger${owner} GROUP BY period ORDER BY period DESC LIMIT 12`,
        [date, date, ...binding],
      ),
      rows(
        actor.role,
        `SELECT status, COUNT(*) AS total FROM (${catalogs.complaints.sql}) ledger${owner} GROUP BY status`,
        binding,
      ),
      rows(
        actor.role,
        actor.role === 'ADMIN'
          ? 'SELECT (SELECT COUNT(*) FROM consumer) AS consumers, (SELECT COUNT(*) FROM meter) AS meters'
          : 'SELECT COUNT(*) AS meters FROM meter WHERE consumer_id=?',
        binding,
      ),
      list('bills', actor),
      rows(
        actor.role,
        `SELECT status, COUNT(*) AS total FROM (${bills}) ledger${owner} GROUP BY status`,
        [date, date, ...binding],
      ),
    ]);
  if (!summary[0] || !assets[0])
    throw new Error('Dashboard aggregate unavailable.');
  return {
    summary: summary[0],
    trend: trend.reverse(),
    complaints,
    assets: assets[0],
    recent: recent.slice(0, 5),
    billStatuses,
  };
}

export async function reports(actor: Actor, first: string, last: string) {
  if (actor.role !== 'ADMIN') throw new Error('Access denied.');
  const { date } = cutoff();
  const [periods, ranking, balances] = await Promise.all([
    rows(
      'ADMIN',
      `WITH billed_months AS (
      SELECT DATE_FORMAT(period,'%Y-%m') AS month, SUM(usage_kwh) AS usage_kwh, SUM(billed) AS billed
      FROM (${bills}) ledger GROUP BY period
    ), payment_months AS (
      SELECT DATE_FORMAT(DATE_ADD(posted_at,INTERVAL 330 MINUTE),'%Y-%m') AS month, SUM(amount_inr) AS collected
      FROM payment WHERE posted_at < DATE_SUB(DATE_ADD(CAST(? AS DATE),INTERVAL 1 DAY), INTERVAL 330 MINUTE)
      GROUP BY month
    ), months AS (SELECT month FROM billed_months UNION SELECT month FROM payment_months)
    SELECT months.month, COALESCE(b.usage_kwh,0.000) AS usage_kwh, COALESCE(b.billed,0.00) AS billed,
      COALESCE(p.collected,0.00) AS collected FROM months LEFT JOIN billed_months b USING(month)
      LEFT JOIN payment_months p USING(month) WHERE months.month BETWEEN ? AND ? ORDER BY months.month`,
      [date, date, date, first, last],
    ),
    rows(
      'ADMIN',
      `SELECT owner, consumer, SUM(usage_kwh) AS usage_kwh FROM (${bills}) ledger
      WHERE DATE_FORMAT(period,'%Y-%m') BETWEEN ? AND ? GROUP BY owner,consumer ORDER BY usage_kwh DESC,owner LIMIT 20`,
      [date, date, first, last],
    ),
    rows(
      'ADMIN',
      `SELECT id, consumer, meter, period, due, outstanding, overdue FROM (${bills}) ledger
      WHERE DATE_FORMAT(period,'%Y-%m') BETWEEN ? AND ? AND outstanding>0
      ORDER BY outstanding DESC, id LIMIT 100`,
      [date, date, first, last],
    ),
  ]);
  return { periods, ranking, balances };
}

export async function billBreakdown(actor: Actor, id: number) {
  const owner = actor.role === 'CONSUMER' ? ' AND m.consumer_id=?' : '';
  return rows(
    actor.role,
    `
    WITH input AS (
      SELECT b.bill_id,b.posted_amount_inr, a.cumulative_kwh AS opening_kwh, z.cumulative_kwh AS closing_kwh,
      z.cumulative_kwh-a.cumulative_kwh AS usage_kwh,
      (SELECT MAX(effective_month) FROM tariff WHERE effective_month<=b.opening_month) AS schedule
      FROM bill b JOIN meter m USING(meter_id)
      JOIN meter_reading a ON (a.meter_id,a.reading_month)=(b.meter_id,b.opening_month)
      JOIN meter_reading z ON (z.meter_id,z.reading_month)=(b.meter_id,b.closing_month)
      WHERE b.bill_id=?${owner}
    ), bands AS (
      SELECT effective_month,lower_kwh,rate_inr_per_kwh,
      LEAD(lower_kwh) OVER(PARTITION BY effective_month ORDER BY lower_kwh) AS upper_kwh FROM tariff
    ), units AS (
      SELECT opening_kwh,closing_kwh,schedule,lower_kwh,upper_kwh,rate_inr_per_kwh,
      GREATEST(0.000, LEAST(usage_kwh,COALESCE(upper_kwh,usage_kwh))-lower_kwh) AS allocated_kwh,
      posted_amount_inr
      FROM input JOIN bands ON effective_month=schedule
    ) SELECT *,ROUND(allocated_kwh*rate_inr_per_kwh,2) AS slab_charge,
     SUM(ROUND(allocated_kwh*rate_inr_per_kwh,2)) OVER() = posted_amount_inr AS reconciles
     FROM units ORDER BY lower_kwh`,
    actor.role === 'CONSUMER' ? [id, actor.consumerId] : [id],
  );
}
