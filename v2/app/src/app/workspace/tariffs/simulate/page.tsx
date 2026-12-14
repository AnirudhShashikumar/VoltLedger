import Link from 'next/link';
import { notFound } from 'next/navigation';
import { Details, PageHeading, rupees, Table, val } from '@/components/ledger';
import { requireActor } from '@/server/auth/session';
import { cutoff } from '@/server/operations/read';
import { simulateTariff, simulationInput } from '@/server/operations/preview';

export default async function Simulation({
  searchParams,
}: {
  searchParams: Promise<Record<string, string | string[] | undefined>>;
}) {
  const actor = await requireActor();
  if (actor.role !== 'ADMIN') notFound();
  const raw = await searchParams;
  const requested = Boolean(raw.month || raw.usage);
  const input = simulationInput.safeParse(raw);
  const slabs = input.success ? await simulateTariff(actor, input.data) : [];
  return (
    <>
      <PageHeading
        title="Tariff simulator"
        description="Estimate a bill using a published tariff. This calculation creates no bill."
      />
      <section className="card">
        <form className="search" aria-label="Simulation inputs">
          <label>
            Billing month
            <input
              name="month"
              type="month"
              required
              defaultValue={
                input.success ? input.data.month : cutoff().date.slice(0, 7)
              }
            />
          </label>
          <label>
            Consumption (kWh)
            <input
              name="usage"
              inputMode="decimal"
              pattern={'[0-9]{1,9}(\\.[0-9]{1,3})?'}
              maxLength={13}
              required
              defaultValue={
                typeof raw.usage === 'string' ? raw.usage : undefined
              }
            />
          </label>
          <button className="action">Calculate estimate</button>
          <Link href="/workspace/tariffs">Published tariffs</Link>
        </form>
        {requested && !input.success && (
          <p role="alert" className="notice error">
            Choose a month and enter consumption with up to three decimal
            places.
          </p>
        )}
        {input.success && !slabs.length && (
          <p className="empty">
            No tariff is published for that billing month.
          </p>
        )}
      </section>
      {slabs[0] && (
        <section className="card">
          <div className="section-head">
            <h2>Estimated charge</h2>
            <strong className="metric-value">{rupees(slabs[0].total)}</strong>
          </div>
          <Details
            row={slabs[0]}
            fields={[['tariff_month', 'Applicable tariff']]}
          />
          <p className="muted">
            Each slab charges only the units in its range. MySQL rounds each
            charge to two decimal places before adding the charges.
          </p>
          <Table
            columns={[
              'From (kWh)',
              'To (kWh)',
              'Allocated (kWh)',
              'Rate (₹/kWh)',
              'Charge',
            ]}
            rows={slabs.map((row) => ({
              key: val(row, 'lower_kwh'),
              cells: [
                val(row, 'lower_kwh'),
                val(row, 'upper_kwh') || 'Open-ended',
                val(row, 'allocated_kwh'),
                val(row, 'rate_inr_per_kwh'),
                rupees(row.charge),
              ],
            }))}
          />
        </section>
      )}
    </>
  );
}
