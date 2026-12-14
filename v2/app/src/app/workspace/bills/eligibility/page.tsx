import Link from 'next/link';
import { notFound } from 'next/navigation';
import { Details, idLink, PageHeading, rupees, val } from '@/components/ledger';
import { requireActor } from '@/server/auth/session';
import {
  billEligibility,
  eligibilityInput,
  simulateTariff,
} from '@/server/operations/preview';

export default async function Eligibility({
  searchParams,
}: {
  searchParams: Promise<Record<string, string | string[] | undefined>>;
}) {
  const actor = await requireActor();
  if (actor.role !== 'ADMIN') notFound();
  const raw = await searchParams;
  const input = eligibilityInput.safeParse(raw);
  const result = input.success
    ? await billEligibility(actor, input.data)
    : undefined;
  const eligible = Boolean(result && !result.reason);
  const estimate =
    input.success && result && eligible
      ? await simulateTariff(actor, {
          month: input.data.month,
          usage: val(result, 'usage_kwh'),
        })
      : [];
  return (
    <>
      <PageHeading
        title="Bill eligibility"
        description="Check a meter’s readings and tariff before running the guarded issuance operation."
      />
      <section className="card">
        <form className="search">
          <label>
            Meter ID
            <input
              name="meter"
              type="number"
              min="1"
              max="4294967295"
              required
              defaultValue={
                typeof raw.meter === 'string' ? raw.meter : undefined
              }
            />
          </label>
          <label>
            Billing month
            <input
              name="month"
              type="month"
              required
              defaultValue={
                typeof raw.month === 'string' ? raw.month : undefined
              }
            />
          </label>
          <button className="action">Check eligibility</button>
        </form>
        {input.success && !result && (
          <p className="empty">No meter matches that ID.</p>
        )}
      </section>
      {result && (
        <section className="card">
          <h2>{val(result, 'meter')}</h2>
          <Details
            row={result}
            fields={[
              ['consumer', 'Consumer'],
              ['opening_month', 'Opening boundary'],
              ['closing_month', 'Closing boundary'],
              ['opening_kwh', 'Opening reading (kWh)'],
              ['closing_kwh', 'Closing reading (kWh)'],
              ['usage_kwh', 'Consumption (kWh)'],
              ['schedule', 'Tariff effective month'],
            ]}
          />
          {eligible ? (
            <p className="notice success" role="status">
              Eligible for issuance.{' '}
              {estimate[0]
                ? 'Estimated charge ' + rupees(estimate[0].total) + '.'
                : ''}
            </p>
          ) : (
            <p className="notice error" role="status">
              {val(result, 'reason')}
            </p>
          )}
          {result.bill ? (
            <Link href={idLink('bills', result.bill)}>Open existing bill</Link>
          ) : (
            <Link
              href={
                '/workspace/bills?meter=' +
                (input.success ? input.data.meter : '') +
                '&month=' +
                (input.success ? input.data.month : '')
              }
            >
              Open billing workspace
            </Link>
          )}
        </section>
      )}
    </>
  );
}
