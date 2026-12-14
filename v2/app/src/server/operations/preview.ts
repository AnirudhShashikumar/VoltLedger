import 'server-only';
import { z } from 'zod';
import { rows } from '@/server/db/client';
import { recordId } from './filters';
import type { Actor } from '@/server/auth/registry';

export const billingMonth = z.string().regex(/^[1-9]\d{3}-(0[1-9]|1[0-2])$/);
export const simulationInput = z.object({
  month: billingMonth,
  usage: z.string().regex(/^\d{1,9}(\.\d{1,3})?$/),
});
export const eligibilityInput = z.object({
  month: billingMonth,
  meter: recordId,
});
export type Scenario = z.infer<typeof simulationInput>;

export async function simulateTariff(actor: Actor, scenario: Scenario) {
  if (actor.role !== 'ADMIN') throw new Error('Access denied.');
  const { month, usage } = simulationInput.parse(scenario);
  return rows(
    'ADMIN',
    `
    WITH selected AS (
      SELECT MAX(effective_month) AS tariff_month FROM tariff WHERE effective_month<=CAST(? AS DATE)
    ), bands AS (
      SELECT tariff_month, lower_kwh,
      LEAD(lower_kwh) OVER(ORDER BY lower_kwh) AS upper_kwh, rate_inr_per_kwh
      FROM tariff JOIN selected ON effective_month=tariff_month
    ), inputs AS (SELECT CAST(? AS DECIMAL(12,3)) AS usage_kwh),
    units AS (
      SELECT bands.*, GREATEST(0.000,LEAST(usage_kwh,COALESCE(upper_kwh,usage_kwh))-lower_kwh) AS allocated_kwh
      FROM bands CROSS JOIN inputs
    ), charges AS (
      SELECT units.*,ROUND(allocated_kwh*rate_inr_per_kwh,2) AS charge FROM units
    )
    SELECT charges.*,SUM(charge) OVER() AS total FROM charges ORDER BY lower_kwh`,
    [month + '-01', usage],
  );
}

export async function billEligibility(
  actor: Actor,
  raw: z.infer<typeof eligibilityInput>,
) {
  if (actor.role !== 'ADMIN') throw new Error('Access denied.');
  const { month, meter } = eligibilityInput.parse(raw);
  const matrix = await rows(
    'ADMIN',
    `
    WITH request AS (SELECT CAST(? AS DATE) AS opening_month, ? AS meter_id)
    SELECT m.meter_number AS meter, c.full_name AS consumer, m.installed_on, req.opening_month,
      DATE_ADD(req.opening_month,INTERVAL 1 MONTH) AS closing_month,
      op.cumulative_kwh AS opening_kwh, cl.cumulative_kwh AS closing_kwh,
      cl.cumulative_kwh-op.cumulative_kwh AS usage_kwh,
      (SELECT MAX(effective_month) FROM tariff WHERE effective_month<=req.opening_month) AS schedule,
      b.bill_id AS bill,
      CASE WHEN req.opening_month<m.installed_on THEN 'The period begins before meter installation.'
        WHEN DATE_ADD(req.opening_month,INTERVAL 1 MONTH)>DATE(UTC_TIMESTAMP()+INTERVAL 330 MINUTE) THEN 'The billing period is still open.'
        WHEN b.bill_id IS NOT NULL THEN 'A bill already exists for this meter and period.'
        WHEN op.meter_id IS NULL OR cl.meter_id IS NULL THEN 'Opening and closing readings are both required.'
        WHEN cl.cumulative_kwh<op.cumulative_kwh THEN 'The closing register reading is below the opening reading.'
        WHEN NOT EXISTS(SELECT 1 FROM tariff WHERE effective_month<=req.opening_month) THEN 'No eligible tariff is published.'
        ELSE '' END AS reason
    FROM request req JOIN meter m ON m.meter_id=req.meter_id JOIN consumer c USING(consumer_id)
    LEFT JOIN meter_reading op ON op.meter_id=m.meter_id AND op.reading_month=req.opening_month
    LEFT JOIN meter_reading cl ON cl.meter_id=m.meter_id AND cl.reading_month=DATE_ADD(req.opening_month,INTERVAL 1 MONTH)
    LEFT JOIN bill b ON b.meter_id=m.meter_id AND b.opening_month=req.opening_month`,
    [month + '-01', meter],
  );
  return matrix[0];
}
